"""
models/product.py

Defines the Product class.

A Product is a simple data container (a "model") that represents one
item in the inventory. It knows nothing about files, menus, or business
rules like "don't allow negative stock" — that logic lives in the
InventoryService (services/inventory_service.py). Keeping the Product
class simple like this is a common OOP practice called "separation of
concerns": each class has one clear job.
"""


class Product:
    """Represents a single product in the inventory."""

    def __init__(self, product_id, name, category, price, quantity, min_stock):
        self.product_id = product_id
        self.name = name
        self.category = category
        self.price = price
        self.quantity = quantity
        self.min_stock = min_stock

    def is_low_stock(self):
        """Returns True if quantity has dropped to or below the minimum stock level."""
        return self.quantity <= self.min_stock

    def total_value(self):
        """Returns the total value of this product: price * quantity."""
        return round(self.price * self.quantity, 2)

    def to_dict(self):
        """
        Converts this Product object into a plain dictionary so it can be
        saved to a JSON file. JSON files cannot store Python objects
        directly, only basic types like dict, list, str, int, float.
        """
        return {
            "product_id": self.product_id,
            "name": self.name,
            "category": self.category,
            "price": self.price,
            "quantity": self.quantity,
            "min_stock": self.min_stock,
        }

    @classmethod
    def from_dict(cls, data):
        """
        Builds a Product object back from a plain dictionary (the reverse
        of to_dict). This is used when loading products back from the
        JSON file when the program starts.
        """
        return cls(
            product_id=data["product_id"],
            name=data["name"],
            category=data["category"],
            price=data["price"],
            quantity=data["quantity"],
            min_stock=data["min_stock"],
        )

    def __str__(self):
        """Human-readable one-line summary, used when printing product tables."""
        flag = " (LOW STOCK)" if self.is_low_stock() else ""
        return (
            f"[{self.product_id}] {self.name} | Category: {self.category} | "
            f"Price: {self.price:.2f} | Qty: {self.quantity} | "
            f"Min: {self.min_stock}{flag}"
        )
