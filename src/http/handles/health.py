"rota pra ver se a api esta saudavel"
from fastapi import APIRouter
from src.service.health import HealthService

router = APIRouter(prefix="/health", tags=["health"])

@router.get("/")
async  def health():

    service = HealthService()

    return service.health()
