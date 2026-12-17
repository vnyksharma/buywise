
from pydantic import BaseModel, Field
from typing import Optional


class LaptopRequirements(BaseModel):
    budget: float = Field(gt=0)
    min_ram_gb: int = Field(default=8, gt=0)
    min_storage_gb: int = Field(default=256, gt=0)
    preferred_processors: list[str] = []
    min_rating: float = Field(default=4.0, ge=0, le=5)
    free_shipping: bool = True
    deadline_days: int = Field(default=90, gt=0)
    preferred_brand: Optional[str] = None
