"""
tests/test_inventory.py

Automated tests for the Inventory Control System, using Python's
built-in `unittest` framework (no extra installation needed).

Each test uses its OWN temporary JSON files (created in a temp folder
and deleted afterwards) so that running the tests never touches or
overwrites the real data/products.json and data/movements.json used by
the actual application.

Run with:
    python -m unittest tests/test_inventory.py -v
"""

import os
import shutil
import tempfile
import unittest
import sys

# Allow "from services.inventory_service import InventoryService" to work
# when this test file is run directly from inside the tests/ folder.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from services.inventory_service import InventoryService


class TestInventoryControlSystem(unittest.TestCase):

    def setUp(self):
        """Runs before every single test: creates a fresh temp data folder."""
        self.temp_dir = tempfile.mkdtemp()
        products_file = os.path.join(self.temp_dir, "products.json")
        movements_file = os.path.join(self.temp_dir, "movements.json")
        self.service = InventoryService(products_file=products_file, movements_file=movements_file)

    def tearDown(self):
        """Runs after every test: deletes the temp data folder."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    # ---------- 1. Add valid product ----------
    def test_add_valid_product(self):
        product = self.service.add_product("P001", "Notebook", "Stationery", 50.0, 100, 10)
        self.assertEqual(product.product_id, "P001")
        self.assertEqual(len(self.service.all_products()), 1)

    # ---------- 2. Duplicate Product ID ----------
    def test_duplicate_product_id_raises_error(self):
        self.service.add_product("P001", "Notebook", "Stationery", 50.0, 100, 10)
        with self.assertRaises(ValueError):
            self.service.add_product("P001", "Pen", "Stationery", 10.0, 50, 5)

    # ---------- 3. Stock In ----------
    def test_stock_in_increases_quantity(self):
        self.service.add_product("P001", "Notebook", "Stationery", 50.0, 100, 10)
        self.service.stock_in("P001", 20)
        product = self.service.find_product("P001")
        self.assertEqual(product.quantity, 120)
        self.assertEqual(len(self.service.movement_history("P001")), 1)

    # ---------- 4. Stock Out ----------
    def test_stock_out_decreases_quantity(self):
        self.service.add_product("P001", "Notebook", "Stationery", 50.0, 100, 10)
        self.service.stock_out("P001", 30)
        product = self.service.find_product("P001")
        self.assertEqual(product.quantity, 70)

    # ---------- 5. Stock Out greater than available stock ----------
    def test_stock_out_more_than_available_raises_error(self):
        self.service.add_product("P001", "Notebook", "Stationery", 50.0, 10, 5)
        with self.assertRaises(ValueError):
            self.service.stock_out("P001", 50)
        # Quantity must remain unchanged after the failed attempt.
        product = self.service.find_product("P001")
        self.assertEqual(product.quantity, 10)

    # ---------- 6. Search existing product ----------
    def test_search_existing_product(self):
        self.service.add_product("P001", "Notebook", "Stationery", 50.0, 100, 10)
        results = self.service.search("note")  # lowercase, partial match
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].product_id, "P001")

    # ---------- 7. Search nonexistent product ----------
    def test_search_nonexistent_product(self):
        self.service.add_product("P001", "Notebook", "Stationery", 50.0, 100, 10)
        results = self.service.search("nonexistentkeyword")
        self.assertEqual(len(results), 0)

    # ---------- 8. Low-stock detection ----------
    def test_low_stock_detection(self):
        self.service.add_product("P001", "Notebook", "Stationery", 50.0, 5, 10)  # low stock
        self.service.add_product("P002", "Pen", "Stationery", 10.0, 100, 10)     # not low stock
        low_stock = self.service.low_stock_products()
        low_stock_ids = [p.product_id for p in low_stock]
        self.assertIn("P001", low_stock_ids)
        self.assertNotIn("P002", low_stock_ids)

    # ---------- 9. Inventory valuation ----------
    def test_inventory_valuation(self):
        self.service.add_product("P001", "Notebook", "Stationery", 50.0, 10, 5)   # value = 500
        self.service.add_product("P002", "Pen", "Stationery", 10.0, 20, 5)        # value = 200
        breakdown, total = self.service.inventory_value()
        self.assertEqual(total, 700.0)
        self.assertEqual(len(breakdown), 2)

    # ---------- 10. Data persistence ----------
    def test_data_persistence_across_service_instances(self):
        self.service.add_product("P001", "Notebook", "Stationery", 50.0, 100, 10)
        # Create a brand-new InventoryService pointed at the SAME files,
        # simulating closing and reopening the application.
        reopened_service = InventoryService(
            products_file=self.service.products_file,
            movements_file=self.service.movements_file,
        )
        product = reopened_service.find_product("P001")
        self.assertIsNotNone(product)
        self.assertEqual(product.name, "Notebook")

    # ---------- extra: validation-related behaviour ----------
    def test_delete_nonexistent_product_raises_error(self):
        with self.assertRaises(ValueError):
            self.service.delete_product("DOES_NOT_EXIST")

    def test_update_product_price(self):
        self.service.add_product("P001", "Notebook", "Stationery", 50.0, 100, 10)
        self.service.update_product("P001", price=60.0)
        product = self.service.find_product("P001")
        self.assertEqual(product.price, 60.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
