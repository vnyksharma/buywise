
from fastapi import APIRouter, Depends

from backend.database.db import SessionLocal
from backend.database.models import SearchRequest, User
from backend.models.requirements import LaptopRequirements
from backend.auth.routes import get_current_user

router = APIRouter(
    prefix="/monitoring",
    tags=["User Monitoring"]
)


@router.post("/create")
def create_monitoring_request(
    requirements: LaptopRequirements,
    current_user: User = Depends(get_current_user)
):

    db = SessionLocal()

    try:
        request = SearchRequest(
            user_id=current_user.id,
            budget=requirements.budget,
            min_ram_gb=requirements.min_ram_gb,
            min_storage_gb=requirements.min_storage_gb,
            preferred_processors=requirements.preferred_processors,
            min_rating=requirements.min_rating,
            free_shipping=requirements.free_shipping,
            deadline_days=requirements.deadline_days,
            preferred_brand=requirements.preferred_brand
        )

        db.add(request)
        db.commit()
        db.refresh(request)

        return {
            "message": "Monitoring request created successfully!",
            "request_id": request.id,
            "user_id": current_user.id,
            "active": request.is_active
        }

    finally:
        db.close()


@router.get("/requests")
def get_monitoring_requests(
    current_user: User = Depends(get_current_user)
):

    db = SessionLocal()

    try:
        requests = (
            db.query(SearchRequest)
            .filter(SearchRequest.user_id == current_user.id)
            .all()
        )

        return [
            {
                "id": request.id,
                "budget": request.budget,
                "brand": request.preferred_brand,
                "deadline_days": request.deadline_days,
                "active": request.is_active
            }
            for request in requests
        ]

    finally:
        db.close()
