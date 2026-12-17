
import json
from pathlib import Path

from backend.rag.vector_store import add_knowledge


# Locate the existing laptop dataset
DATA_FILE = Path("data/laptops.json")


def ingest_products():

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        products = json.load(file)

    print(f"Found {len(products)} products.")

    for product in products:

        content = f"""
        Product Name: {product['name']}
        Brand: {product['brand']}
        Price: Rs. {product['price']}
        RAM: {product['ram_gb']} GB
        Storage: {product['storage_gb']} GB
        Processor: {product['processor']}
        Rating: {product['rating']} out of 5
        Free Shipping: {product['free_shipping']}
        Website: {product['website']}

        This is a sample product listing in the BuyWise AI dataset.
        """

        metadata = {
            "product_id": product["id"],
            "brand": product["brand"],
            "price": product["price"],
            "ram_gb": product["ram_gb"],
            "storage_gb": product["storage_gb"]
        }

        result = add_knowledge(
            document_id=f"product_{product['id']}",
            content=content,
            metadata=metadata
        )

        print(
            f"Added: {product['name']} | "
            f"Status: {result['status']}"
        )

    print("\nProduct ingestion completed!")


if __name__ == "__main__":
    ingest_products()
