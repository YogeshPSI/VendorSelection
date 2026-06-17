from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import datetime, date
from uuid import UUID

class VendorBase(BaseModel):
    vendor_code: str = Field(..., max_length=20)
    vendor_name: str = Field(..., max_length=200)
    trade_name: Optional[str] = Field(None, max_length=200)
    country_code: str = Field(..., max_length=3)
    company_type: str = Field(..., max_length=20)
    company_size: str = Field(..., max_length=12)
    founded_year: Optional[int] = None
    annual_revenue_usd: Optional[int] = None
    employee_count: Optional[int] = None
    hq_address: Optional[str] = None
    hq_city: Optional[str] = Field(None, max_length=100)
    hq_postal_code: Optional[str] = Field(None, max_length=20)
    website: Optional[str] = Field(None, max_length=200)
    duns_number: Optional[str] = Field(None, max_length=20)
    tax_id: Optional[str] = Field(None, max_length=50)
    duns_credit_rating: Optional[str] = Field(None, max_length=10)
    tier: int = Field(1, ge=1, le=3)
    is_active: bool = True
    is_preferred: bool = False
    is_strategic: bool = False
    blacklist_flag: bool = False
    blacklist_reason: Optional[str] = None
    notes: Optional[str] = None

class VendorCreate(VendorBase):
    pass

class VendorResponse(VendorBase):
    vendor_id: UUID
    onboarding_date: date
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class VendorSearchFilter(BaseModel):
    country_code: Optional[str] = None
    hq_city: Optional[str] = None
    minimum_revenue_usd: Optional[int] = None
    company_type: Optional[str] = None
    is_active: Optional[bool] = None

class VendorScoringResult(BaseModel):
    vendor_score: float
    risk_level: str
    recommendation: str

class VendorEnrichedResponse(VendorResponse):
    score: Optional[VendorScoringResult] = None
