
from fastapi import APIRouter

from backend.models.requirements import LaptopRequirements
from backend.services.product_filter import filter_laptops
from backend.services.deal_scorer import score_deals
from backend.services.price_tracker import save_price_history

router = APIRouter(
    prefix="/laptops",
    tags=["Laptop Search"]
)


@router.post("/search")
def search_laptops(requirements: LaptopRequirements):

    matching_laptops = filter_laptops(requirements)

    ranked_laptops = score_deals(matching_laptops)

    save_price_history(ranked_laptops)

    return {
        "message": "Laptop search, ranking and price tracking completed!",
        "total_matches": len(ranked_laptops),
        "products": ranked_laptops
    }
