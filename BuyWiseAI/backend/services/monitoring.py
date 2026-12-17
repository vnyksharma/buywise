
from backend.database.db import SessionLocal
from backend.database.models import SearchRequest

from backend.models.requirements import LaptopRequirements

from backend.services.product_filter import filter_laptops
from backend.services.deal_scorer import score_deals
from backend.services.price_tracker import save_price_history


def monitor_products():

    print("\nBuyWise: Checking saved monitoring requests...")

    db = SessionLocal()

    try:
        requests = (
            db.query(SearchRequest)
            .filter(SearchRequest.is_active == True)
            .all()
        )

        saved_requests = []

        for request in requests:

            requirements = LaptopRequirements(
                budget=request.budget,
                min_ram_gb=request.min_ram_gb,
                min_storage_gb=request.min_storage_gb,
                preferred_processors=request.preferred_processors or [],
                min_rating=request.min_rating,
                free_shipping=request.free_shipping,
                deadline_days=request.deadline_days,
                preferred_brand=request.preferred_brand
            )

            saved_requests.append((request.id, requirements))

    finally:
        db.close()

    if not saved_requests:
        print("BuyWise: No active monitoring requests.")
        return

    for request_id, requirements in saved_requests:

        matching_products = filter_laptops(requirements)

        ranked_products = score_deals(matching_products)

        save_price_history(ranked_products)

        print(
            f"Request {request_id}: "
            f"Found {len(ranked_products)} matching laptops."
        )

    print("BuyWise: Monitoring cycle completed!")
