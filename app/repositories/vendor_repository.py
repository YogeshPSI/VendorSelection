from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from uuid import UUID

from app.models.vendor import Vendor
from app.schemas.vendor import VendorCreate, VendorSearchFilter

class VendorRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_vendor(self, vendor: VendorCreate) -> Vendor:
        db_vendor = Vendor(**vendor.model_dump())
        self.session.add(db_vendor)
        await self.session.commit()
        await self.session.refresh(db_vendor)
        return db_vendor

    async def get_vendor(self, vendor_id: UUID) -> Optional[Vendor]:
        query = select(Vendor).where(Vendor.vendor_id == vendor_id)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def get_all_vendors(self, limit: int = 100, offset: int = 0) -> List[Vendor]:
        query = select(Vendor).limit(limit).offset(offset)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def search_vendors(self, filters: VendorSearchFilter, limit: int = 100) -> List[Vendor]:
        query = select(Vendor)
        
        if filters.country_code:
            query = query.where(Vendor.country_code == filters.country_code)
        if filters.hq_city:
            query = query.where(Vendor.hq_city.ilike(f"%{filters.hq_city}%"))
        if filters.minimum_revenue_usd is not None:
            query = query.where(Vendor.annual_revenue_usd >= filters.minimum_revenue_usd)
        if filters.company_type:
            query = query.where(Vendor.company_type == filters.company_type)
        if filters.is_active is not None:
            query = query.where(Vendor.is_active == filters.is_active)
            
        query = query.limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())
