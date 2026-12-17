
import asyncio

from mcp.server.mcpserver import MCPServer

from backend.models.requirements import LaptopRequirements
from backend.services.product_filter import filter_laptops
from backend.services.deal_scorer import score_deals
from backend.services.price_tracker import save_price_history
from backend.services.deal_detector import detect_price_drop

from backend.database.db import SessionLocal
from backend.database.models import PriceHistory


# Initialize MCP server
server = MCPServer(
    name="BuyWise AI",
    version="1.0.0",
    instructions="AI shopping research assistant for laptop search, price history and deal detection."
)


@server.tool(
    name="search_laptops",
    description="Search and rank laptops based on budget, RAM, storage, rating, brand and processor."
)
def search_laptops(
    budget: float,
    min_ram_gb: int = 8,
    min_storage_gb: int = 256,
    min_rating: float = 4.0,
    preferred_brand: str | None = None,
    preferred_processors: list[str] | None = None,
    free_shipping: bool = True
) -> dict:

    requirements = LaptopRequirements(
        budget=budget,
        min_ram_gb=min_ram_gb,
        min_storage_gb=min_storage_gb,
        min_rating=min_rating,
        preferred_brand=preferred_brand,
        preferred_processors=preferred_processors or [],
        free_shipping=free_shipping
    )

    products = filter_laptops(requirements)
    ranked_products = score_deals(products)

    if ranked_products:
        save_price_history(ranked_products)

    return {
        "total_matches": len(ranked_products),
        "products": ranked_products
    }


@server.tool(
    name="get_price_history",
    description="Retrieve historical price records for a laptop using its product ID."
)
def get_price_history(product_id: int) -> dict:

    db = SessionLocal()

    try:
        records = (
            db.query(PriceHistory)
            .filter(PriceHistory.product_id == product_id)
            .order_by(PriceHistory.id.desc())
            .all()
        )

        return {
            "product_id": product_id,
            "total_records": len(records),
            "history": [
                {
                    "product_name": record.product_name,
                    "price": record.price,
                    "website": record.website,
                    "recorded_at": (
                        record.recorded_at.isoformat()
                        if record.recorded_at else None
                    )
                }
                for record in records
            ]
        }

    finally:
        db.close()


@server.tool(
    name="detect_price_drop",
    description="Check whether a laptop has experienced a price drop."
)
def check_price_drop(product_id: int) -> dict:

    return detect_price_drop(product_id)


if __name__ == "__main__":
    asyncio.run(server.run_stdio_async())
