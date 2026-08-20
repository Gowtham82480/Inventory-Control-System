"""
utils/file_handler.py

Handles all reading and writing of JSON files.

Keeping this logic in its own module means the rest of the program
(InventoryService, main.py) never has to worry about file paths, JSON
formatting, or missing/corrupted files directly. If we ever wanted to
swap JSON for another storage format, this is the only file we would
need to change.
"""

import json
import os


def ensure_data_directory(directory_path):
    """Creates the data directory if it does not already exist."""
    if not os.path.exists(directory_path):
        os.makedirs(directory_path)


def load_json(file_path, default_value):
    """
    Loads and returns data from a JSON file.

    If the file does not exist, it is created with default_value and
    default_value is returned. If the file exists but contains invalid
    (corrupted) JSON, the error is caught, a warning is printed, and
    default_value is returned instead of crashing the program.
    """
    directory = os.path.dirname(file_path)
    if directory:
        ensure_data_directory(directory)

    if not os.path.exists(file_path):
        save_json(file_path, default_value)
        return default_value

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if content == "":
                # Empty file counts as "no data yet".
                return default_value
            return json.loads(content)
    except (json.JSONDecodeError, OSError) as error:
        print(
            f"Warning: could not read '{file_path}' ({error}). "
            f"Starting with empty data for this file instead."
        )
        return default_value


def save_json(file_path, data):
    """Saves data to a JSON file, creating the parent directory if needed."""
    directory = os.path.dirname(file_path)
    if directory:
        ensure_data_directory(directory)

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
