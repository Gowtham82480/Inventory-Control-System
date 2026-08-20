"""
services/inventory_service.py

Contains the InventoryService class — the "business logic" layer of the
application. Every rule about how the inventory works (no duplicate IDs,
no negative stock, how low-stock is decided, how valuation is
calculated) lives here, in one place, separate from the menu code in
main.py and separate from the Product data class.

This separation means:
- main.py only deals with asking the user for input and printing output.
- inventory_service.py only deals with the rules of the inventory.
- product.py only deals with representing one product's data.
"""

from datetime import datetime

from models.product import Product
from utils.file_handler import load_json, save_json


class InventoryService:
    """Manages products and stock movements, and handles JSON persistence."""

    def __init__(self, products_file="data/products.json", movements_file="data/movements.json"):
        self.products_file = products_file
        self.movements_file = movements_file

        # self.products is a dictionary of {product_id: Product object}.
        # A dictionary is used instead of a list because looking up a
        # product by its ID (which we do very often) is much faster
        # with a dictionary than searching through a list every time.
        self.products = {}
        self.movements = []  # a list of movement-record dictionaries

        self._load_products()
        self._load_movements()

    # ------------------------------------------------------------------
    # Persistence (loading / saving)
    # ------------------------------------------------------------------

    def _load_products(self):
        raw_products = load_json(self.products_file, default_value=[])
        self.products = {}
        for item in raw_products:
            try:
                product = Product.from_dict(item)
                self.products[product.product_id] = product
            except (KeyError, TypeError):
                # Skip any record that is missing required fields instead
                # of crashing the whole application.
                print(f"Warning: skipped a corrupted product record: {item}")

    def _load_movements(self):
        self.movements = load_json(self.movements_file, default_value=[])

    def _save_products(self):
        data = [product.to_dict() for product in self.products.values()]
        save_json(self.products_file, data)

    def _save_movements(self):
        save_json(self.movements_file, self.movements)

    # ------------------------------------------------------------------
    # Product management
    # ------------------------------------------------------------------

    def add_product(self, product_id, name, category, price, quantity, min_stock):
        """Adds a new product. Raises ValueError if the Product ID already exists."""
        if product_id in self.products:
            raise ValueError(f"Product ID '{product_id}' already exists.")

        product = Product(product_id, name, category, price, quantity, min_stock)
        self.products[product_id] = product
        self._save_products()
        return product

    def update_product(self, product_id, name=None, category=None, price=None, min_stock=None):
        """
        Updates an existing product's details.
        Quantity is intentionally NOT editable here — quantity should only
        change through stock_in() / stock_out() so that every stock change
        is always recorded in the movement history.
        """
        product = self.find_product(product_id)
        if product is None:
            raise ValueError(f"Product ID '{product_id}' not found.")

        if name is not None:
            product.name = name
        if category is not None:
            product.category = category
        if price is not None:
            product.price = price
        if min_stock is not None:
            product.min_stock = min_stock

        self._save_products()
        return product

    def delete_product(self, product_id):
        """Deletes a product. Raises ValueError if it does not exist."""
        if product_id not in self.products:
            raise ValueError(f"Product ID '{product_id}' not found.")
        del self.products[product_id]
        self._save_products()

    def find_product(self, product_id):
        """Returns the Product with this ID, or None if it does not exist."""
        return self.products.get(product_id)

    def all_products(self):
        """Returns a list of all products."""
        return list(self.products.values())

    # ------------------------------------------------------------------
    # Stock management
    # ------------------------------------------------------------------

    def stock_in(self, product_id, quantity):
        """Increases a product's quantity and records the movement."""
        product = self.find_product(product_id)
        if product is None:
            raise ValueError(f"Product ID '{product_id}' not found.")

        product.quantity = product.quantity + quantity
        self._save_products()
        self._record_movement(product, "STOCK IN", quantity)

    def stock_out(self, product_id, quantity):
        """
        Decreases a product's quantity and records the movement.
        Raises ValueError if the requested quantity is greater than the
        available stock, WITHOUT modifying the stock in that case.
        """
        product = self.find_product(product_id)
        if product is None:
            raise ValueError(f"Product ID '{product_id}' not found.")

        if quantity > product.quantity:
            raise ValueError(
                f"Cannot remove {quantity} units — only {product.quantity} "
                f"units of '{product.name}' are available."
            )

        product.quantity = product.quantity - quantity
        self._save_products()
        self._record_movement(product, "STOCK OUT", quantity)

    def _record_movement(self, product, movement_type, quantity):
        """Appends a stock movement record and saves it to movements.json."""
        movement = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "product_id": product.product_id,
            "product_name": product.name,
            "movement_type": movement_type,
            "quantity": quantity,
        }
        self.movements.append(movement)
        self._save_movements()

    def movement_history(self, product_id=None):
        """
        Returns the full movement history, or only the movements for one
        product if product_id is given.
        """
        if product_id is None:
            return self.movements
        return [m for m in self.movements if m["product_id"] == product_id]

    # ------------------------------------------------------------------
    # Search, filter, sort
    # ------------------------------------------------------------------

    def search(self, keyword):
        """
        Case-insensitive search across Product ID, name, and category.
        Returns a list of matching products.
        """
        keyword = keyword.strip().lower()
        results = []
        for product in self.products.values():
            if (
                keyword in product.product_id.lower()
                or keyword in product.name.lower()
                or keyword in product.category.lower()
            ):
                results.append(product)
        return results

    def filter_by_category(self, category):
        """Returns all products whose category matches (case-insensitive)."""
        category = category.strip().lower()
        return [p for p in self.products.values() if p.category.lower() == category]

    def sort_products(self, key="name", reverse=False):
        """
        Returns all products sorted by the given key.
        key can be "name", "price", or "quantity".
        """
        valid_keys = {"name": lambda p: p.name.lower(), "price": lambda p: p.price, "quantity": lambda p: p.quantity}
        if key not in valid_keys:
            raise ValueError(f"Invalid sort key '{key}'. Choose from: {', '.join(valid_keys)}.")
        return sorted(self.products.values(), key=valid_keys[key], reverse=reverse)

    # ------------------------------------------------------------------
    # Low stock and valuation
    # ------------------------------------------------------------------

    def low_stock_products(self):
        """Returns all products where quantity <= min_stock."""
        return [p for p in self.products.values() if p.is_low_stock()]

    def inventory_value(self):
        """
        Returns a tuple: (list of (product, value) pairs, total_value).
        Product Value = Price * Quantity for each product.
        Total Inventory Value = sum of all product values.
        """
        breakdown = [(p, p.total_value()) for p in self.products.values()]
        total = round(sum(value for _, value in breakdown), 2)
        return breakdown, total
