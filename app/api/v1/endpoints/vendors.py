from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel, Field

from app.schemas.vendor import VendorCreate, VendorResponse, VendorSearchFilter, VendorEnrichedResponse
from app.repositories.vendor_repository import VendorRepository
from app.dependencies.database import get_vendor_repository, with_db_session
from app.agents.tool_registry import registry
from app.ml.scoring import MLScoringService

router = APIRouter()

# --- Tool Registrations for LLM Agent ---

@registry.register(
    name="get_vendor_by_id",
    description="Fetch a specific vendor's details using their unique vendor ID.",
    parameters={"vendor_id": {"type": "string", "description": "The unique UUID of the vendor"}}
)
@with_db_session
async def tool_get_vendor_by_id(vendor_id: str, session=None):
    repo = VendorRepository(session)
    try:
        vendor_uuid = UUID(vendor_id)
    except ValueError:
        return None
    vendor = await repo.get_vendor(vendor_uuid)
    if vendor:
        # SQLAlchemy model to dict, this handles UUID serialization issues sometimes but usually fine
        return {
            "vendor_id": str(vendor.vendor_id),
            "vendor_code": vendor.vendor_code,
            "vendor_name": vendor.vendor_name,
            "country_code": vendor.country_code,
            "company_type": vendor.company_type,
            "company_size": vendor.company_size,
            "is_active": vendor.is_active
        }
    return None

@registry.register(
    name="search_vendors",
    description="Search for vendors based on filters like country_code, hq_city, minimum_revenue_usd, company_type, and is_active.",
    parameters={
        "country_code": {"type": "string", "description": "Country code (e.g., USA, IND)"},
        "hq_city": {"type": "string", "description": "City to filter vendors by (e.g. Mumbai, Delhi)"},
        "minimum_revenue_usd": {"type": "integer", "description": "Minimum annual revenue in USD"},
        "company_type": {"type": "string", "description": "Vendor company type (e.g., MANUFACTURER, SERVICE_PROVIDER)"},
        "is_active": {"type": "boolean", "description": "Whether the vendor is active"}
    }
)
@with_db_session
async def tool_search_vendors(
    country_code: Optional[str] = None,
    hq_city: Optional[str] = None,
    minimum_revenue_usd: Optional[int] = None,
    company_type: Optional[str] = None,
    is_active: Optional[bool] = None,
    session=None
):
    repo = VendorRepository(session)
    filters = VendorSearchFilter(
        country_code=country_code,
        hq_city=hq_city, 
        minimum_revenue_usd=minimum_revenue_usd, 
        company_type=company_type, 
        is_active=is_active
    )
    vendors = await repo.search_vendors(filters)
    return [{"vendor_id": str(v.vendor_id), "vendor_name": v.vendor_name} for v in vendors]

# --- Schemas for ML Training Data ---
# NOTE: These should ideally be in app/schemas/vendor.py

class ItemInfo(BaseModel):
    item_name: str
    category: str
    capacity_per_month: int
    lead_time_days: int

class PerformanceRecord(BaseModel):
    year: int
    on_time_delivery_rate: float
    quality_rating: float
    contracts_completed: int

class VendorTrainingData(BaseModel):
    # Base vendor fields, inferred from other parts of the code
    vendor_id: UUID
    vendor_code: str
    vendor_name: str
    country_code: Optional[str] = None
    company_type: Optional[str] = None
    company_size: Optional[str] = None
    is_active: bool
    annual_revenue_usd: Optional[float] = None
    founded_year: Optional[int] = None
    employee_count: Optional[int] = None
    hq_city: Optional[str] = None

    # Enriched data for ML
    items: List[ItemInfo]
    geopolitical_risk: str = Field(description="Estimated geopolitical risk of the vendor's country. e.g., 'low', 'medium', 'high'")
    performance_history: List[PerformanceRecord]
    
    # Target variable for training
    historical_score: float = Field(description="Historical performance score for the vendor, used as the training target.")

    model_config = {"from_attributes": True}

# --- FastAPI Endpoints ---

@router.post("/", response_model=VendorResponse)
async def create_vendor(vendor: VendorCreate, repo: VendorRepository = Depends(get_vendor_repository)):
    return await repo.create_vendor(vendor)

@router.get("/", response_model=List[VendorResponse])
async def get_all_vendors(
    limit: int = Query(100, ge=1),
    offset: int = Query(0, ge=0),
    repo: VendorRepository = Depends(get_vendor_repository)
):
    return await repo.get_all_vendors(limit, offset)

@router.get("/search", response_model=List[VendorResponse])
async def search_vendors(
    country_code: Optional[str] = None,
    hq_city: Optional[str] = None,
    minimum_revenue_usd: Optional[int] = None,
    company_type: Optional[str] = None,
    is_active: Optional[bool] = None,
    repo: VendorRepository = Depends(get_vendor_repository)
):
    filters = VendorSearchFilter(
        country_code=country_code,
        hq_city=hq_city,
        minimum_revenue_usd=minimum_revenue_usd,
        company_type=company_type,
        is_active=is_active
    )
    return await repo.search_vendors(filters)

@router.get("/training-data", response_model=List[VendorTrainingData])
async def get_training_data(
    repo: VendorRepository = Depends(get_vendor_repository),
    limit: int = Query(100, ge=1, description="Number of records to return for training."),
    offset: int = Query(0, ge=0)
):
    """
    Provides a dataset of enriched vendor information for training machine learning models.
    This data is a combination of vendor profiles, product catalogs, performance history,
    and mock geopolitical data.
    """
    vendors = await repo.get_all_vendors(limit=limit, offset=offset)
    if not vendors:
        return []

    training_data = []
    for vendor in vendors:
        # In a real application, this data would be fetched from various sources (other tables, services).
        # Here, we simulate this data for demonstration.
        
        # 1. Simulate fetching related items/products for the vendor
        items = [
            ItemInfo(item_name="Widget A", category="Electronics", capacity_per_month=10000, lead_time_days=15),
            ItemInfo(item_name="Gadget B", category="Mechanical", capacity_per_month=50000, lead_time_days=30),
        ]

        # 2. Simulate fetching historical performance data
        performance_history = [
            PerformanceRecord(year=2022, on_time_delivery_rate=0.95, quality_rating=4.5, contracts_completed=120),
            PerformanceRecord(year=2023, on_time_delivery_rate=0.97, quality_rating=4.7, contracts_completed=150),
        ]

        # 3. Simulate geopolitical risk assessment
        geopolitical_risk = "low"
        if vendor.country_code in ["XYZ", "ABC"]: # Fictional unstable countries
            geopolitical_risk = "high"
        
        # 4. Simulate a historical score to be used as the ML target
        historical_score = (performance_history[-1].on_time_delivery_rate * 50) + (performance_history[-1].quality_rating * 10)

        # 5. Combine ORM model with simulated data into the response model
        training_record = VendorTrainingData(
            vendor_id=vendor.vendor_id,
            vendor_code=vendor.vendor_code,
            vendor_name=vendor.vendor_name,
            country_code=vendor.country_code,
            company_type=vendor.company_type,
            company_size=vendor.company_size,
            is_active=vendor.is_active,
            annual_revenue_usd=vendor.annual_revenue_usd,
            founded_year=vendor.founded_year,
            employee_count=vendor.employee_count,
            hq_city=vendor.hq_city,
            items=items,
            performance_history=performance_history,
            geopolitical_risk=geopolitical_risk,
            historical_score=round(historical_score, 2)
        )
        training_data.append(training_record)

    return training_data

@router.get("/{vendor_id}", response_model=VendorResponse)
async def get_vendor(vendor_id: UUID, repo: VendorRepository = Depends(get_vendor_repository)):
    vendor = await repo.get_vendor(vendor_id)
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
    return vendor

@router.post("/{vendor_id}/score", response_model=VendorEnrichedResponse)
async def score_vendor(vendor_id: UUID, repo: VendorRepository = Depends(get_vendor_repository)):
    vendor = await repo.get_vendor(vendor_id)
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
        
    score_result = MLScoringService.score_vendor(
        annual_revenue=vendor.annual_revenue_usd or 0,
        years_in_business=2026 - (vendor.founded_year or 2026), # Estimate years in business
        employee_count=vendor.employee_count or 0
    )
    
    response = VendorEnrichedResponse.model_validate(vendor)
    response.score = score_result
    return response
