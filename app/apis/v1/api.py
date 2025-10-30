from fastapi import APIRouter
from app.apis.v1.endpoints import todos

api_router = APIRouter()

api_router.include_router(todos.router)