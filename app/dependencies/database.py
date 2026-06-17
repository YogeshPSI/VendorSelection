from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from functools import wraps
from app.database.session import get_db_session, AsyncSessionLocal
from app.repositories.vendor_repository import VendorRepository

def get_vendor_repository(session: AsyncSession = Depends(get_db_session)) -> VendorRepository:
    return VendorRepository(session=session)

def with_db_session(func):
    """Decorator to inject a database session into a function."""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        async with AsyncSessionLocal() as session:
            kwargs['session'] = session
            return await func(*args, **kwargs)
    return wrapper

