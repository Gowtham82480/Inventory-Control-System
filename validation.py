"""
utils/validation.py

Small, reusable input-validation functions.

Each function checks one thing and raises a ValueError with a clear
message if the input is invalid. Raising an exception (instead of
returning True/False) means the calling code can use a single
try/except block to catch every possible problem, which keeps
main.py and inventory_service.py clean.
"""


def validate_non_empty_string(value, field_name):
    """Raises ValueError if value is empty or only whitespace."""
    if value is None or str(value).strip() == "":
        raise ValueError(f"{field_name} cannot be empty.")
    return str(value).strip()


def validate_price(value):
    """
    Validates that price is a number and is not negative.
    Accepts input as a string (e.g. from the CLI) or as a number.
    """
    try:
        price = float(value)
    except (TypeError, ValueError):
        raise ValueError("Price must be a valid number.")
    if price < 0:
        raise ValueError("Price cannot be negative.")
    return round(price, 2)


def validate_quantity(value):
    """
    Validates that quantity is a whole number and is not negative.
    """
    try:
        quantity = int(value)
    except (TypeError, ValueError):
        raise ValueError("Quantity must be a valid whole number.")
    if quantity < 0:
        raise ValueError("Quantity cannot be negative.")
    return quantity


def validate_min_stock(value):
    """Validates the minimum stock level (same rules as quantity)."""
    try:
        min_stock = int(value)
    except (TypeError, ValueError):
        raise ValueError("Minimum stock level must be a valid whole number.")
    if min_stock < 0:
        raise ValueError("Minimum stock level cannot be negative.")
    return min_stock


def validate_movement_quantity(value):
    """
    Validates a stock movement quantity (used for Stock In / Stock Out).
    Must be a whole number greater than zero — moving zero or a negative
    amount of stock does not make sense.
    """
    try:
        quantity = int(value)
    except (TypeError, ValueError):
        raise ValueError("Quantity must be a valid whole number.")
    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero.")
    return quantity
