
from backend.database.db import SessionLocal
from backend.database.models import PriceHistory


def detect_price_drop(product_id: int):

    db = SessionLocal()

    try:
        records = (
            db.query(PriceHistory)
            .filter(PriceHistory.product_id == product_id)
            .order_by(PriceHistory.id.desc())
            .limit(2)
            .all()
        )

        if len(records) < 2:
            return {
                "deal_found": False,
                "message": "Not enough price history to compare."
            }

        latest = records[0]
        previous = records[1]

        price_difference = previous.price - latest.price

        if price_difference <= 0:
            return {
                "deal_found": False,
                "message": "No price drop detected.",
                "previous_price": previous.price,
                "current_price": latest.price
            }

        percentage_drop = (
            price_difference / previous.price
        ) * 100

        return {
            "deal_found": True,
            "product_name": latest.product_name,
            "previous_price": previous.price,
            "current_price": latest.price,
            "price_drop": round(price_difference, 2),
            "discount_percentage": round(percentage_drop, 2)
        }

    finally:
        db.close()
    