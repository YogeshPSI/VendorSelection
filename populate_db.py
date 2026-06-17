import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
from app.core.config import settings

async def populate_db():
    engine = create_async_engine(settings.async_database_url)
    async with engine.begin() as conn:
        print("Inserting Countries...")
        await conn.execute(text("""
            INSERT INTO vendor.countries (country_code, country_name, region, sub_region, currency_code, is_sanctioned, risk_tier)
            VALUES 
                ('USA', 'United States', 'Americas', 'Northern America', 'USD', false, 'A'),
                ('IND', 'India', 'Asia', 'Southern Asia', 'INR', false, 'B'),
                ('CHN', 'China', 'Asia', 'Eastern Asia', 'CNY', false, 'B'),
                ('DEU', 'Germany', 'Europe', 'Western Europe', 'EUR', false, 'A')
            ON CONFLICT DO NOTHING;
        """))

        print("Inserting Vendors...")
        # Get country codes just to ensure they exist (foreign key check)
        await conn.execute(text("""
            INSERT INTO vendor.vendors (
                vendor_id, vendor_code, vendor_name, country_code, company_type, company_size, 
                founded_year, annual_revenue_usd, employee_count, hq_city, tier, is_active, blacklist_flag
            ) VALUES 
                -- Vendor A (Safe/Premium)
                ('11111111-1111-1111-1111-111111111111', 'V-USA-001', 'TechGiant Corp', 'USA', 'MANUFACTURER', 'ENTERPRISE', 
                 1990, 500000000, 10000, 'San Jose', 1, true, false),
                 
                -- Vendor B (Cheap/Risky)
                ('22222222-2222-2222-2222-222222222222', 'V-IND-001', 'Global Tech Distributors', 'IND', 'DISTRIBUTOR', 'SME', 
                 2018, 2000000, 50, 'Mumbai', 3, true, false),
                 
                -- Vendor C (Mid-Tier Specialist)
                ('33333333-3333-3333-3333-333333333333', 'V-DEU-001', 'Precision Services GmbH', 'DEU', 'SERVICE_PROVIDER', 'SME', 
                 2005, 15000000, 200, 'Berlin', 2, true, false),
                 
                -- Vendor D (Blacklisted/Inactive)
                ('44444444-4444-4444-4444-444444444444', 'V-CHN-001', 'Shady Traders Ltd', 'CHN', 'TRADER', 'MICRO', 
                 2020, 500000, 10, 'Shenzhen', 3, false, true)
            ON CONFLICT (vendor_id) DO NOTHING;
            -- We might hit a conflict on unique constraints (vendor_code), but let's try vendor_id first for idempotency
        """))

        print("Inserting Products...")
        await conn.execute(text("""
            INSERT INTO vendor.products_catalog (
                product_id, product_code, product_name, category, sub_category, unit_of_measure, is_active
            ) VALUES 
                ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', 'P-IT-001', 'Enterprise Laptop', 'IT', 'Hardware', 'EA', true),
                ('bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', 'P-FUR-001', 'Ergonomic Office Desk', 'Furniture', 'Desks', 'EA', true)
            ON CONFLICT (product_id) DO NOTHING;
        """))

        print("Inserting Vendor Products mapping...")
        await conn.execute(text("""
            INSERT INTO vendor.vendor_products (
                vendor_product_id, vendor_id, product_id, unit_price, currency_code, 
                min_order_qty, lead_time_days, is_active
            ) VALUES 
                -- TechGiant sells Laptops (Expensive, fast)
                (gen_random_uuid(), '11111111-1111-1111-1111-111111111111', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', 1200.00, 'USD', 10, 5, true),
                
                -- Global Tech sells Laptops (Cheap, slow)
                (gen_random_uuid(), '22222222-2222-2222-2222-222222222222', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', 800.00, 'USD', 50, 30, true),
                
                -- Precision Services sells Desks
                (gen_random_uuid(), '33333333-3333-3333-3333-333333333333', 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', 450.00, 'EUR', 5, 14, true)
            ON CONFLICT DO NOTHING;
        """))
        print("Database population complete!")

asyncio.run(populate_db())
