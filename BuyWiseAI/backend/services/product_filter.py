
import json
from pathlib import Path

from backend.models.requirements import LaptopRequirements


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = PROJECT_ROOT / "data" / "laptops.json"


def load_laptops():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def filter_laptops(requirements: LaptopRequirements):

    laptops = load_laptops()
    matching_laptops = []

    for laptop in laptops:

        if laptop["price"] > requirements.budget:
            continue

        if laptop["ram_gb"] < requirements.min_ram_gb:
            continue

        if laptop["storage_gb"] < requirements.min_storage_gb:
            continue

        if laptop["rating"] < requirements.min_rating:
            continue

        if requirements.free_shipping and not laptop["free_shipping"]:
            continue

        if requirements.preferred_brand:
            if laptop["brand"].lower() != requirements.preferred_brand.lower():
                continue

        if requirements.preferred_processors:
            processors = [
                processor.lower()
                for processor in requirements.preferred_processors
            ]

            if not any(
                processor in laptop["processor"].lower()
                for processor in processors
            ):
                continue

        matching_laptops.append(laptop)

    return matching_laptops

