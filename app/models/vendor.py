from sqlalchemy import Column, String, Integer, BigInteger, SmallInteger, Text, Date, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import text, func
from app.models.base import Base
import uuid

class Vendor(Base):
    __tablename__ = "vendors"
    __table_args__ = {"schema": "vendor"}

    vendor_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=text("gen_random_uuid()"))
    vendor_code = Column(String(20), unique=True, nullable=False)
    vendor_name = Column(String(200), index=True, nullable=False)
    trade_name = Column(String(200), nullable=True)
    country_code = Column(String(3), index=True, nullable=False)
    company_type = Column(String(20), nullable=False)
    company_size = Column(String(12), nullable=False)
    founded_year = Column(SmallInteger, nullable=True)
    annual_revenue_usd = Column(BigInteger, nullable=True)
    employee_count = Column(Integer, nullable=True)
    hq_address = Column(Text, nullable=True)
    hq_city = Column(String(100), nullable=True)
    hq_postal_code = Column(String(20), nullable=True)
    website = Column(String(200), nullable=True)
    duns_number = Column(String(20), unique=True, nullable=True)
    tax_id = Column(String(50), nullable=True)
    duns_credit_rating = Column(String(10), nullable=True)
    onboarding_date = Column(Date, nullable=False, server_default=func.current_date())
    tier = Column(SmallInteger, index=True, nullable=False, server_default=text("1"))
    is_active = Column(Boolean, index=True, nullable=False, server_default=text("true"))
    is_preferred = Column(Boolean, index=True, nullable=False, server_default=text("false"))
    is_strategic = Column(Boolean, nullable=False, server_default=text("false"))
    blacklist_flag = Column(Boolean, index=True, nullable=False, server_default=text("false"))
    blacklist_reason = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
