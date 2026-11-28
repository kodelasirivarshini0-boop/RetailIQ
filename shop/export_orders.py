
import csv
import hashlib
from pathlib import Path

from database import orders_collection


# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Output CSV file
OUTPUT_FILE = BASE_DIR / "data" / "shop_orders.csv"


def create_customer_id(email):
    """Create an anonymous, consistent customer ID."""
    email_hash = hashlib.sha256(
        email.lower().strip().encode("utf-8")
    ).hexdigest()

    return email_hash[:12]


def export_orders():

    orders = list(orders_collection.find({}))

    if not orders:
        print("No orders found in MongoDB.")
        print("Place an order on the shopping website first.")
        return

    columns = [
        "InvoiceNo",
        "StockCode",
        "Description",
        "Quantity",
        "InvoiceDate",
        "UnitPrice",
        "CustomerID",
        "Country",
        "TotalPrice"
    ]

    rows = []

    for order in orders:

        invoice_no = order.get("invoice_no", "")
        invoice_date = order.get("invoice_date", "")
        email = order.get("email", "")
        country = order.get("country", "India")

        customer_id = create_customer_id(email) if email else ""

        for item in order.get("items", []):

            rows.append({
                "InvoiceNo": invoice_no,
                "StockCode": item.get("stock_code", ""),
                "Description": item.get("description", ""),
                "Quantity": item.get("quantity", 0),
                "InvoiceDate": invoice_date,
                "UnitPrice": item.get("unit_price", 0),
                "CustomerID": customer_id,
                "Country": country,
                "TotalPrice": item.get("total_price", 0)
            })

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)

    print("MongoDB orders exported successfully!")
    print("Total order items:", len(rows))
    print("CSV file location:", OUTPUT_FILE)


if __name__ == "__main__":
    export_orders()
