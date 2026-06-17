import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
from app.core.config import settings

async def check_data():
    engine = create_async_engine(settings.async_database_url)
    async with engine.connect() as conn:
        tables = [
            "vendor.countries",
            "vendor.vendors",
            "vendor.products_catalog",
            "vendor.vendor_products"
        ]
        
        for table in tables:
            print(f"\n--- Data in {table} ---")
            try:
                result = await conn.execute(text(f"SELECT * FROM {table} LIMIT 10;"))
                rows = result.fetchall()
                if not rows:
                    print("(No data)")
                else:
                    for row in rows:
                        print(dict(row._mapping))
            except Exception as e:
                print(f"Error querying {table}: {e}")

asyncio.run(check_data())
