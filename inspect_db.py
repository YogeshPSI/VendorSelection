import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text

async def inspect_db():
    from app.core.config import settings
    engine = create_async_engine(settings.async_database_url)
    async with engine.connect() as conn:
        # Get all schemas
        result = await conn.execute(text("SELECT schema_name FROM information_schema.schemata WHERE schema_name NOT IN ('information_schema', 'pg_catalog', 'pg_toast');"))
        schemas = [row[0] for row in result]
        
        for schema in schemas:
            print(f"--- SCHEMA: {schema} ---")
            tables_result = await conn.execute(text(f"SELECT table_name FROM information_schema.tables WHERE table_schema = '{schema}';"))
            tables = [row[0] for row in tables_result]
            
            for table in tables:
                print(f"\nTable: {schema}.{table}")
                cols_result = await conn.execute(text(f"SELECT column_name, data_type FROM information_schema.columns WHERE table_schema = '{schema}' AND table_name = '{table}';"))
                for row in cols_result:
                    print(f"  - {row[0]}: {row[1]}")
                print()

asyncio.run(inspect_db())
