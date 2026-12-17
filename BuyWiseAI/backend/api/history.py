from backend.services.deal_detector import detect_price_drop
from fastapi import APIRouter, HTTPException

from backend.database.db import SessionLocal
from backend.database.models import PriceHistory

router = APIRouter(
    prefix="/history",
    tags=["Price History"]
)


@router.get("/{product_id}")
def get_price_history(product_id: int):

    db = SessionLocal()

    try:
        records = (
            db.query(PriceHistory)
            .filter(PriceHistory.product_id == product_id)
            .order_by(PriceHistory.recorded_at.asc())
            .all()
        )

        if not records:
            raise HTTPException(
                status_code=404,
                detail="No price history found for this product"
            )

        return {
            "product_id": product_id,
            "product_name": records[0].product_name,
            "total_records": len(records),
            "price_history": [
                {
                    "price": record.price,
                    "website": record.website,
                    "recorded_at": record.recorded_at
                }
                for record in records
            ]
        }

    finally:
        db.close()
@router.get("/deal/{product_id}")
def check_deal(product_id: int):

    result = detect_price_drop(product_id)

    return result
