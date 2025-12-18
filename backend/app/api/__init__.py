from fastapi import APIRouter
from app.api.metabolites import router as metabolites_router
from app.api.scraper import router as scraper_router

api_router = APIRouter()
api_router.include_router(metabolites_router, prefix="/metabolites", tags=["metabolites"])
api_router.include_router(scraper_router, tags=["scraper"])
