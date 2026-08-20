# Inventory Control System

A command-line Inventory Control System built in pure Python, using JSON
files for persistent storage. This project corresponds to **Project #4 —
Inventory Control System** from the 100-project Python challenge library.

## Problem Statement

Small businesses need a simple way to track what products they have, how
much of each product is in stock, when stock is added or sold, which
products are running low, and how much their total inventory is worth.
Doing this by hand (or in a spreadsheet) is error-prone — it's easy to
lose track of stock history, accidentally allow negative stock, or miss
that a product needs reordering.

## Objective

Build a functional, easy-to-understand Python application that lets a
user manage products and stock movements from a simple menu, while
automatically saving all data to disk so nothing is lost when the
program closes.

## Features

- **Product Management** — add, view, update, delete, and search products.
- **Stock Management** — Stock In and Stock Out operations, with every
  movement recorded in a history log (date/time, product, type, quantity).
- **Negative stock prevention** — Stock Out is rejected (with a clear
  error message) if it would take quantity below zero; stock is left
  unchanged.
- **Search** — case-insensitive search by Product ID, name, or category.
- **Filtering & Sorting** — filter by category, sort by name/price/quantity,
  view only low-stock products.
- **Low-Stock Alerts** — any product whose quantity has dropped to or
  below its own minimum stock level is flagged, with a dedicated report.
- **Inventory Valuation** — per-product value (Price × Quantity) and total
  inventory value across all products.
- **JSON Persistence** — all products and stock movements are saved to
  `data/products.json` and `data/movements.json`, and reloaded automatically
  the next time the program runs. Missing or corrupted files are handled
  gracefully instead of crashing the program.
- **Input validation** — every user input is validated with clear error
  messages (empty fields, invalid/negative numbers, duplicate IDs,
  product not found, insufficient stock, invalid menu choices).

## Technologies Used

- Python 3 (standard library only — no third-party packages required)
- `json` — persistent storage
- `datetime` — timestamps for stock movements
- `unittest` — automated testing
- No paid APIs, cloud services, databases, or authentication of any kind.

## Requirements

- Python 3.8 or newer
- No external packages need to be installed (no `pip install` required)

## Project Structure

```
Inventory_Control_System/
│
├── main.py                      # CLI entry point (menu + user interaction)
│
├── models/
│   └── product.py                # Product class (data model)
│
├── services/
│   └── inventory_service.py      # Business logic (rules, calculations)
│
├── utils/
│   ├── file_handler.py           # JSON load/save helpers
│   └── validation.py             # Input validation functions
│
├── data/
│   ├── products.json             # Saved product data
│   └── movements.json            # Saved stock movement history
│
├── tests/
│   └── test_inventory.py         # Automated unittest test cases
│
├── README.md
└── PROJECT_REPORT.md
```

## Installation / Setup

1. Make sure Python 3 is installed:
   ```
   python3 --version
   ```
2. Copy the `Inventory_Control_System` folder to your computer.
3. No further installation is required — the project only uses Python's
   standard library.

## How to Run the Application

From inside the `Inventory_Control_System` folder, run:

```
python3 main.py
```

You will see a numbered menu. Type the number of the option you want and
press Enter. The very first time you run it, the `data/` folder and its
JSON files are created automatically if they don't already exist. Sample
seed data (4 products, 2 movements) is included so the app has something
to demonstrate immediately — you can delete these entries yourself
through the menu if you want to start empty.

## How to Run the Tests

From inside the `Inventory_Control_System` folder, run:

```
python3 -m unittest tests.test_inventory -v
```

This runs 12 automated test cases (the assignment asked for at least 5;
10 core scenarios plus 2 extra were included) and prints a pass/fail
result for each one. The tests use their own temporary JSON files, so
running them never affects your real `data/products.json` or
`data/movements.json`.

## Sample Usage

```
==========================================
        INVENTORY CONTROL SYSTEM
==========================================
1. Add Product
2. View Products
3. Update Product
4. Delete Product
5. Stock In
6. Stock Out
7. Search Product
8. Filter / Sort Products
9. Low Stock Report
10. Inventory Valuation
11. Stock Movement History
12. Exit
==========================================
Enter your choice (1-12): 2

--- All Products ---
ID      Name              Category           Price     Qty   Min  Status
------------------------------------------------------------------------
P001    Notebook          Stationery         50.00     100    20  OK
P002    Ball Pen          Stationery         10.00       8    15  LOW STOCK
P003    USB Cable         Electronics       150.00      40    10  OK
P004    Desk Lamp         Electronics       450.00       5     5  LOW STOCK
```

## Testing Details

The `tests/test_inventory.py` file covers:

1. Adding a valid product
2. Rejecting a duplicate Product ID
3. Stock In increases quantity correctly
4. Stock Out decreases quantity correctly
5. Stock Out greater than available stock is rejected and stock is unchanged
6. Searching for an existing product
7. Searching for a keyword that matches nothing
8. Low-stock detection (quantity <= minimum stock)
9. Inventory valuation (per-product and total)
10. Data persistence (data survives closing and reopening the "application")
11. Deleting a product that does not exist raises an error
12. Updating a product's price

All 12 tests pass. Run them yourself with the command above to verify.

## Limitations

- This is a single-user, single-machine, command-line application — there
  is no multi-user access, no network access, and no login/authentication.
- JSON files are not designed for very large datasets (thousands of
  products); a real database would be more appropriate at that scale.
- There is no "undo" for stock movements — a mistaken Stock In/Out must be
  corrected with an opposite movement.
- Product categories are free-text, not chosen from a fixed list, so
  category names must be typed consistently to filter correctly.

## Future Improvements

- Add a simple text-based or CSV export of reports.
- Add unit price history / cost tracking (e.g. average purchase cost).
- Add multi-user support with basic login.
- Replace JSON storage with SQLite for larger inventories, while keeping
  the same `InventoryService` interface.
- Add a basic GUI (e.g. with `tkinter`) on top of the existing service layer.
