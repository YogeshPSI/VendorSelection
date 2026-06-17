import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_health_check(async_client: AsyncClient):
    response = await async_client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

@pytest.mark.asyncio
async def test_create_vendor(async_client: AsyncClient):
    payload = {
        "vendor_code": "V-001",
        "vendor_name": "Test Vendor Pvt Ltd",
        "country_code": "IND",
        "company_type": "SERVICE_PROVIDER",
        "company_size": "SME",
        "annual_revenue_usd": 5000000,
        "employee_count": 150,
        "founded_year": 2016
    }
    response = await async_client.post("/api/v1/vendors/", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["vendor_name"] == payload["vendor_name"]
    assert "vendor_id" in data

@pytest.mark.asyncio
async def test_get_vendors(async_client: AsyncClient):
    response = await async_client.get("/api/v1/vendors/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0

@pytest.mark.asyncio
async def test_score_vendor(async_client: AsyncClient):
    # First create a vendor
    payload = {
        "vendor_code": "V-002",
        "vendor_name": "Scoring Test Vendor",
        "country_code": "IND",
        "company_type": "DISTRIBUTOR",
        "company_size": "LARGE",
        "annual_revenue_usd": 12000000,
        "employee_count": 300,
        "founded_year": 2011
    }
    create_response = await async_client.post("/api/v1/vendors/", json=payload)
    vendor_id = create_response.json()["vendor_id"]

    # Now score it
    score_response = await async_client.post(f"/api/v1/vendors/{vendor_id}/score")
    assert score_response.status_code == 200
    data = score_response.json()
    assert "score" in data
    assert data["score"]["risk_level"] in ["Low", "Medium", "High"]
