# Project Report — Inventory Control System

## 1. Problem Understanding

Businesses that sell physical products need to know, at any moment: what
products exist, how many units of each are on hand, when stock was added
or sold, which products are running low and need reordering, and how
much money is tied up in current stock. Without a system, this
information is scattered, easy to lose, and easy to get wrong — for
example, accidentally recording a sale of more units than are actually
in stock. Project #4 asks for a program that manages this information
reliably: products, stock movements, search, low-stock alerts, and
inventory valuation, all backed by data that survives closing the
program.

## 2. Proposed Approach

The system is built as a command-line Python application organised into
three layers:

1. A **data layer** (`models/product.py`) that defines what a single
   product looks like.
2. A **logic layer** (`services/inventory_service.py`) that contains
   every rule of the system: no duplicate IDs, no negative stock, how
   low-stock is decided, how valuation is calculated, and how data is
   loaded from and saved to JSON files.
3. A **presentation layer** (`main.py`) that shows the menu, reads user
   input, validates it, and calls the logic layer to do the actual work.

Splitting the program this way means each file has one clear job, which
makes the program easier to read, easier to test, and easier to explain.

## 3. System Design

### Classes

- **`Product`** (`models/product.py`) — holds `product_id`, `name`,
  `category`, `price`, `quantity`, and `min_stock`. It has two helper
  methods, `is_low_stock()` and `total_value()`, plus `to_dict()` /
  `from_dict()` so it can be converted to and from JSON.

- **`InventoryService`** (`services/inventory_service.py`) — holds all
  products in a dictionary keyed by `product_id` (a dictionary was
  chosen over a list because looking up a product by ID — which happens
  on almost every operation — is much faster in a dictionary than
  scanning a list) and all stock movements in a list, in the order they
  happened. It exposes methods such as `add_product()`,
  `update_product()`, `delete_product()`, `find_product()`,
  `stock_in()`, `stock_out()`, `search()`, `filter_by_category()`,
  `sort_products()`, `low_stock_products()`, `inventory_value()`, and
  `movement_history()`.

### Data structures

- `self.products`: `dict[str, Product]` — fast lookup by Product ID.
- `self.movements`: `list[dict]` — an ordered log; each entry records
  `timestamp`, `product_id`, `product_name`, `movement_type`
  (`"STOCK IN"` or `"STOCK OUT"`), and `quantity`.

### Data files

- `data/products.json` — a JSON array of product dictionaries.
- `data/movements.json` — a JSON array of movement dictionaries.

## 4. Implementation

Key functions and what they do:

- `InventoryService.add_product()` — checks the Product ID isn't already
  used, creates a `Product`, stores it, and saves to disk.
- `InventoryService.stock_in()` / `stock_out()` — adjust `quantity`
  (`stock_out` refuses to go below zero and leaves quantity unchanged if
  the request is too large), then call `_record_movement()` to append
  and save a history entry.
- `InventoryService.low_stock_products()` — returns every product where
  `quantity <= min_stock`.
- `InventoryService.inventory_value()` — computes `price * quantity` for
  each product and sums them for the total.
- `utils/file_handler.py` — `load_json()` and `save_json()` centralise
  all file I/O, including creating the `data/` folder if missing and
  recovering gracefully from a corrupted JSON file (it prints a warning
  and starts with empty data instead of crashing).
- `utils/validation.py` — small functions like `validate_price()` and
  `validate_quantity()` that raise a `ValueError` with a clear message
  when input is invalid, so `main.py` can catch every problem with one
  `try/except ValueError` block per menu action.

## 5. Technical Decisions

- **JSON for storage**: JSON is human-readable, needs no server or
  installation, is built into Python's standard library (`json`
  module), and maps naturally onto Python dictionaries and lists — a
  good fit for a small, zero-cost student project.
- **OOP (Product + InventoryService)**: representing a product as an
  object keeps its data and related behaviour (`is_low_stock()`,
  `total_value()`) together, and a dedicated service class keeps all
  business rules in one place instead of scattered across the menu code.
- **Modular file structure**: separating models, services, utils, and
  the CLI (`main.py`) means each file can be understood, tested, and
  explained independently, and it mirrors how larger real-world Python
  projects are organised.
- **Validation functions raising exceptions**: using `ValueError` for
  bad input (rather than returning `True`/`False`) lets the calling code
  use a single `try/except` to catch any of several possible problems
  at once, keeping the CLI code short and readable.
- **Dictionary for product storage**: chosen over a list because product
  lookups by ID happen constantly (in stock in/out, update, delete,
  find) and a dictionary look-up is direct, rather than needing to
  search every item.

## 6. Testing

Twelve automated tests were written using Python's built-in `unittest`
framework, covering: adding a valid product, rejecting a duplicate
Product ID, Stock In, Stock Out, Stock Out exceeding available stock,
searching for an existing product, searching for a non-existent keyword,
low-stock detection, inventory valuation, data persistence across
"restarting" the service, deleting a non-existent product, and updating
a product's price.

Each test creates its own temporary JSON files (via Python's `tempfile`
module) so tests never interfere with the real `data/` files or with
each other.

**Result:** all 12 tests pass —

```
Ran 12 tests in 0.017s

OK
```

The application's menu was also manually exercised end-to-end (viewing
products, searching, low-stock report, inventory valuation) to confirm
the CLI itself runs without errors on top of the tested service layer.

## 7. Challenges

- **Preventing negative stock without duplicating logic**: it would have
  been easy to check "is there enough stock?" separately in `main.py`
  and again in the service layer, risking the two checks disagreeing.
- **Handling a corrupted or missing JSON file** without crashing the
  whole program on startup.
- **Keeping the menu code simple** while still validating many different
  kinds of bad input (empty fields, non-numeric price, negative
  quantity, and so on).

## 8. Solutions

- The negative-stock check was placed **only** inside
  `InventoryService.stock_out()`, so there is exactly one place in the
  whole program where that rule is enforced; `main.py` just displays
  whatever error message it raises.
- `utils/file_handler.py` wraps file reads in a `try/except` for
  `json.JSONDecodeError` and `OSError`; on failure it prints a warning
  and returns an empty default value instead of letting the exception
  crash the program.
- Small, single-purpose validation functions in `utils/validation.py`
  were written once and reused everywhere input is collected, instead of
  repeating validation code in every menu function.

## 9. Limitations

- No concurrent/multi-user access — only one instance of the program
  should write to the data files at a time.
- No authentication or user accounts.
- JSON storage does not scale well to very large numbers of products.
- No undo feature for a mistaken stock movement.

## 10. Future Scope

- Export reports (low-stock, valuation) to CSV or PDF.
- Track purchase cost separately from selling price, for profit reports.
- Move storage from JSON to SQLite while keeping the same
  `InventoryService` method names, so the rest of the program would not
  need to change.
- Add a basic graphical interface using `tkinter`, reusing the existing
  `InventoryService` as-is.
