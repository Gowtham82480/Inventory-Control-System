"""
main.py

Entry point for the Inventory Control System.

This file ONLY handles the command-line menu: printing options, reading
what the user types, and calling the InventoryService to do the actual
work. It deliberately contains no business rules (like "no negative
stock") — those live in services/inventory_service.py. This is a common
beginner-friendly design pattern: keep the "user interface" separate
from the "logic".
"""

import os
import sys

from services.inventory_service import InventoryService
from utils.validation import (
    validate_non_empty_string,
    validate_price,
    validate_quantity,
    validate_min_stock,
    validate_movement_quantity,
)

if os.name == "nt":
    os.system("")

RESET = "\033[0m"
BOLD = "\033[1m"
CYAN = "\033[36m"
GREEN = "\033[32m"
RED = "\033[31m"
YELLOW = "\033[33m"
MAGENTA = "\033[35m"
BLUE = "\033[34m"


def colorize(text, color):
    """Applies color to text only when stdout supports ANSI codes."""
    if sys.stdout.isatty():
        return f"{color}{text}{RESET}"
    return text


MENU_TEXT = f"""
{BOLD}{CYAN}=========================================={RESET}
{BOLD}{CYAN}        INVENTORY CONTROL SYSTEM{RESET}
{BOLD}{CYAN}=========================================={RESET}
{GREEN}1.{RESET} Add Product
{GREEN}2.{RESET} View Products
{GREEN}3.{RESET} Update Product
{GREEN}4.{RESET} Delete Product
{GREEN}5.{RESET} Stock In
{GREEN}6.{RESET} Stock Out
{GREEN}7.{RESET} Search Product
{GREEN}8.{RESET} Filter / Sort Products
{GREEN}9.{RESET} Low Stock Report
{GREEN}10.{RESET} Inventory Valuation
{GREEN}11.{RESET} Stock Movement History
{GREEN}12.{RESET} Exit
{BOLD}{CYAN}=========================================={RESET}
"""


def print_section(title):
    print(colorize(f"\n--- {title} ---", MAGENTA))


def print_success(message):
    print(colorize(message, GREEN))


def print_error(message):
    print(colorize(f"Error: {message}", RED))


def print_warning(message):
    print(colorize(message, YELLOW))


def print_products(products):
    """Prints a list of Product objects as a simple table."""
    if not products:
        print(colorize("No products to display.", YELLOW))
        return
    print(colorize(f"{'ID':<8}{'Name':<18}{'Category':<14}{'Price':>10}{'Qty':>8}{'Min':>6}  Status", BLUE))
    print(colorize("-" * 72, CYAN))
    for p in products:
        status = "LOW STOCK" if p.is_low_stock() else "OK"
        status_color = RED if p.is_low_stock() else GREEN
        print(f"{p.product_id:<8}{p.name:<18}{p.category:<14}{p.price:>10.2f}{p.quantity:>8}{p.min_stock:>6}  {colorize(status, status_color)}")


def prompt_add_product(service):
    print_section("Add Product")
    try:
        product_id = validate_non_empty_string(input(colorize("Product ID: ", YELLOW)), "Product ID")
        name = validate_non_empty_string(input(colorize("Product name: ", YELLOW)), "Product name")
        category = validate_non_empty_string(input(colorize("Category: ", YELLOW)), "Category")
        price = validate_price(input(colorize("Price: ", YELLOW)))
        quantity = validate_quantity(input(colorize("Quantity: ", YELLOW)))
        min_stock = validate_min_stock(input(colorize("Minimum stock level: ", YELLOW)))

        service.add_product(product_id, name, category, price, quantity, min_stock)
        print_success(f"Product '{name}' added successfully.")
    except ValueError as error:
        print_error(str(error))


def prompt_view_products(service):
    print_section("All Products")
    print_products(service.all_products())


def prompt_update_product(service):
    print_section("Update Product")
    try:
        product_id = validate_non_empty_string(input(colorize("Product ID to update: ", YELLOW)), "Product ID")
        product = service.find_product(product_id)
        if product is None:
            print_error(f"Product ID '{product_id}' not found.")
            return

        print_warning("Leave a field blank to keep its current value.")
        name_in = input(colorize(f"Name [{product.name}]: ", YELLOW)).strip()
        category_in = input(colorize(f"Category [{product.category}]: ", YELLOW)).strip()
        price_in = input(colorize(f"Price [{product.price}]: ", YELLOW)).strip()
        min_stock_in = input(colorize(f"Minimum stock [{product.min_stock}]: ", YELLOW)).strip()

        name = validate_non_empty_string(name_in, "Name") if name_in else None
        category = validate_non_empty_string(category_in, "Category") if category_in else None
        price = validate_price(price_in) if price_in else None
        min_stock = validate_min_stock(min_stock_in) if min_stock_in else None

        service.update_product(product_id, name=name, category=category, price=price, min_stock=min_stock)
        print_success("Product updated successfully.")
    except ValueError as error:
        print_error(str(error))


def prompt_delete_product(service):
    print_section("Delete Product")
    try:
        product_id = validate_non_empty_string(input(colorize("Product ID to delete: ", YELLOW)), "Product ID")
        service.delete_product(product_id)
        print_success("Product deleted successfully.")
    except ValueError as error:
        print_error(str(error))


def prompt_stock_in(service):
    print_section("Stock In")
    try:
        product_id = validate_non_empty_string(input(colorize("Product ID: ", YELLOW)), "Product ID")
        quantity = validate_movement_quantity(input(colorize("Quantity to add: ", YELLOW)))
        service.stock_in(product_id, quantity)
        print_success("Stock added successfully.")
    except ValueError as error:
        print_error(str(error))


def prompt_stock_out(service):
    print_section("Stock Out")
    try:
        product_id = validate_non_empty_string(input(colorize("Product ID: ", YELLOW)), "Product ID")
        quantity = validate_movement_quantity(input(colorize("Quantity to remove: ", YELLOW)))
        service.stock_out(product_id, quantity)
        print_success("Stock removed successfully.")
    except ValueError as error:
        print_error(str(error))


def prompt_search(service):
    print_section("Search Product")
    keyword = input(colorize("Enter Product ID, name, or category to search: ", YELLOW)).strip()
    if keyword == "":
        print_error("Search keyword cannot be empty.")
        return
    results = service.search(keyword)
    print_products(results)


def prompt_filter_sort(service):
    print_section("Filter / Sort Products")
    print(colorize("1. Show low-stock products", GREEN))
    print(colorize("2. Sort by name", GREEN))
    print(colorize("3. Sort by price", GREEN))
    print(colorize("4. Sort by quantity", GREEN))
    print(colorize("5. Filter by category", GREEN))
    choice = input(colorize("Choose an option: ", YELLOW)).strip()

    if choice == "1":
        print_products(service.low_stock_products())
    elif choice == "2":
        print_products(service.sort_products(key="name"))
    elif choice == "3":
        print_products(service.sort_products(key="price"))
    elif choice == "4":
        print_products(service.sort_products(key="quantity"))
    elif choice == "5":
        category = input(colorize("Category to filter by: ", YELLOW)).strip()
        print_products(service.filter_by_category(category))
    else:
        print_error("Invalid choice.")


def prompt_low_stock_report(service):
    print_section("Low Stock Report")
    products = service.low_stock_products()
    if not products:
        print_warning("No products are currently low on stock.")
    else:
        print_products(products)


def prompt_inventory_valuation(service):
    print_section("Inventory Valuation")
    breakdown, total = service.inventory_value()
    if not breakdown:
        print_warning("No products to value.")
        return
    print(colorize(f"{'ID':<8}{'Name':<18}{'Price':>10}{'Qty':>8}{'Value':>12}", BLUE))
    print(colorize("-" * 56, CYAN))
    for product, value in breakdown:
        print(f"{product.product_id:<8}{product.name:<18}{product.price:>10.2f}{product.quantity:>8}{value:>12.2f}")
    print(colorize("-" * 56, CYAN))
    print(colorize(f"TOTAL INVENTORY VALUE: {total:.2f}", GREEN))


def prompt_movement_history(service):
    print_section("Stock Movement History")
    product_id = input(colorize("Enter Product ID (leave blank for all products): ", YELLOW)).strip()
    history = service.movement_history(product_id if product_id else None)
    if not history:
        print_warning("No movements recorded.")
        return
    print(colorize(f"{'Timestamp':<20}{'ID':<8}{'Name':<18}{'Type':<12}{'Qty':>6}", BLUE))
    print(colorize("-" * 66, CYAN))
    for m in history:
        print(f"{m['timestamp']:<20}{m['product_id']:<8}{m['product_name']:<18}{m['movement_type']:<12}{m['quantity']:>6}")


def main():
    service = InventoryService()

    while True:
        print(MENU_TEXT)
        choice = input(colorize("Enter your choice (1-12): ", YELLOW)).strip()

        if choice == "1":
            prompt_add_product(service)
        elif choice == "2":
            prompt_view_products(service)
        elif choice == "3":
            prompt_update_product(service)
        elif choice == "4":
            prompt_delete_product(service)
        elif choice == "5":
            prompt_stock_in(service)
        elif choice == "6":
            prompt_stock_out(service)
        elif choice == "7":
            prompt_search(service)
        elif choice == "8":
            prompt_filter_sort(service)
        elif choice == "9":
            prompt_low_stock_report(service)
        elif choice == "10":
            prompt_inventory_valuation(service)
        elif choice == "11":
            prompt_movement_history(service)
        elif choice == "12":
            print_success("Exiting Inventory Control System. Goodbye!")
            break
        else:
            print_error("Invalid menu choice. Please enter a number from 1 to 12.")


if __name__ == "__main__":
    main()
