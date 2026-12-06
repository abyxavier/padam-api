from fastapi import APIRouter
from typing import Dict

health_router = APIRouter(tags=["Health"])


@health_router.get("/health")
async def health_check() -> Dict[str, str]:
    return {"status": "Padam backend is healthy and running! 🚀"}
