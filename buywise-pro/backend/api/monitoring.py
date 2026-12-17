
from fastapi import APIRouter, Depends

from backend.database.db import SessionLocal
from backend.database.models import User, PriceAlert
from backend.auth.routes import get_current_user

router = APIRouter(
    prefix="/monitoring",
    tags=["User Monitoring"]
)


@router.get("/alerts")
def get_reached_alerts(
    current_user: User = Depends(get_current_user)
):

    db = SessionLocal()

    try:
        alerts = db.query(PriceAlert).filter(
            PriceAlert.user_id == current_user.id,
            PriceAlert.triggered_price.isnot(None)
        ).all()

        return [
            {"name": a.product_name, "price": a.triggered_price, "target": a.target_price}
            for a in alerts
        ]

    finally:
        db.close()
