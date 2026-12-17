"""Replace the catalogue with your own data:  python import_laptops.py laptops.csv
CSV columns: name,brand,price,ram_gb,storage_gb,processor,rating,free_shipping,website,product_url
Optional columns: gpu,weight_kg,battery_hours
Existing laptops keep their id (matched by name), so price history and alerts stay correct."""
import csv
import json
import sys
from pathlib import Path

DATA = Path(__file__).parent / "data" / "laptops.json"

old = {p["name"].lower(): p["id"] for p in json.loads(DATA.read_text(encoding="utf-8"))}
next_id = max(old.values(), default=0) + 1
laptops = []

with open(sys.argv[1], newline="", encoding="utf-8-sig") as file:
    for row in csv.DictReader(file):
        name = row["name"].strip()
        product_id = old.get(name.lower())
        if product_id is None:
            product_id, next_id = next_id, next_id + 1
        laptops.append({
            "id": product_id, "name": name, "brand": row["brand"].strip(),
            "price": float(row["price"]), "ram_gb": int(row["ram_gb"]),
            "storage_gb": int(row["storage_gb"]), "processor": row["processor"].strip(),
            "rating": float(row["rating"]),
            "free_shipping": row["free_shipping"].strip().lower() in ("true", "yes", "1"),
            "website": row["website"].strip(), "product_url": row["product_url"].strip(),
        })
        for column, convert in (("gpu", str), ("weight_kg", float), ("battery_hours", float)):
            value = (row.get(column) or "").strip()
            if value:
                laptops[-1][column] = convert(value)

DATA.write_text(json.dumps(laptops, indent=2), encoding="utf-8")
print(f"Saved {len(laptops)} laptops.")
