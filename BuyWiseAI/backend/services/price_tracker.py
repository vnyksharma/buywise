
from backend.database.db import SessionLocal
from backend.database.models import PriceHistory


def save_price_history(products):

    db = SessionLocal()

    try:
        for product in products:

            record = PriceHistory(
                product_id=product["id"],
                product_name=product["name"],
                price=product["price"],
                website=product["website"],
                product_url=product["product_url"]
            )

            db.add(record)

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
