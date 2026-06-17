from fastapi import APIRouter
from app.api.v1.endpoints import vendors, chat

api_router = APIRouter()
api_router.include_router(chat.router, prefix="/chat", tags=["AI Chat"])
api_router.include_router(vendors.router, prefix="/vendors", tags=["Vendors"])
