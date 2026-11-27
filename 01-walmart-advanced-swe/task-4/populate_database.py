#!/usr/bin/env python3
"""Walmart Forage - Task 4: Data Munging.

Reads the three shipping spreadsheets and populates shipment_database.db.

- shipping_data_0.csv is self-contained: one row is one shipment of
  one product, so each row is inserted as-is.
- shipping_data_1.csv holds one product per row: rows are grouped by
  shipment_identifier, and the quantity of a product in a shipment is
  the number of rows for that (shipment, product) pair.
- shipping_data_2.csv holds the origin and destination for each
  shipment_identifier in spreadsheet 1.

Columns not present in the database schema (on_time, driver_identifier)
are deliberately ignored.

Usage: run from the repository root:
    python3 populate_database.py [path/to/shipment_database.db]
"""
import csv
import sqlite3
import sys
from collections import Counter

DB_PATH = sys.argv[1] if len(sys.argv) > 1 else "shipment_database.db"
DATA_DIR = "data"


def get_or_create_product(cursor, name):
    """Return the id for a product name, inserting it if it is new."""
    cursor.execute("SELECT id FROM product WHERE name = ?", (name,))
    row = cursor.fetchone()
    if row:
        return row[0]
    cursor.execute("INSERT INTO product (name) VALUES (?)", (name,))
    return cursor.lastrowid


def insert_shipment(cursor, product_name, quantity, origin, destination):
    """Insert one shipment row, creating the product if needed."""
    product_id = get_or_create_product(cursor, product_name)
    cursor.execute(
        "INSERT INTO shipment (product_id, quantity, origin, destination)"
        " VALUES (?, ?, ?, ?)",
        (product_id, int(quantity), origin, destination),
    )


def load_spreadsheet_0(cursor):
    """Self-contained: each row is one shipment of one product."""
    count = 0
    with open(f"{DATA_DIR}/shipping_data_0.csv", newline="",
              encoding="utf-8") as f:
        for row in csv.DictReader(f):
            insert_shipment(cursor, row["product"],
                            row["product_quantity"],
                            row["origin_warehouse"],
                            row["destination_store"])
            count += 1
    return count


def load_spreadsheets_1_and_2(cursor):
    """Group spreadsheet 1 rows by shipment; origin/destination for
    each shipment come from spreadsheet 2."""
    with open(f"{DATA_DIR}/shipping_data_2.csv", newline="",
              encoding="utf-8") as f:
        routes = {row["shipment_identifier"]:
                  (row["origin_warehouse"], row["destination_store"])
                  for row in csv.DictReader(f)}

    # One row per product in a shipment; the quantity of a product is
    # the number of rows for that (shipment, product) pair.
    quantities = Counter()
    with open(f"{DATA_DIR}/shipping_data_1.csv", newline="",
              encoding="utf-8") as f:
        for row in csv.DictReader(f):
            quantities[(row["shipment_identifier"], row["product"])] += 1

    count = 0
    for (shipment_id, product), quantity in quantities.items():
        origin, destination = routes[shipment_id]
        insert_shipment(cursor, product, quantity, origin, destination)
        count += 1
    return count


def main():
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()
    try:
        from_0 = load_spreadsheet_0(cursor)
        from_1 = load_spreadsheets_1_and_2(cursor)
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
    print(f"Inserted {from_0} shipments from spreadsheet 0.")
    print(f"Inserted {from_1} shipments from spreadsheets 1 + 2.")
    print(f"Total shipments inserted: {from_0 + from_1}.")


if __name__ == "__main__":
    main()
