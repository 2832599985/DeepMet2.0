from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
import math

from app.database import get_db
from app.models.metabolite import MetaboliteStatus
from app.schemas.metabolite import (
    MetaboliteCreate,
    MetaboliteUpdate,
    MetaboliteResponse,
    MetaboliteListResponse,
    ClassificationResponse,
)
from app.services.metabolite_service import MetaboliteService
from app.config import get_settings

router = APIRouter()
settings = get_settings()


@router.get("", response_model=MetaboliteListResponse)
async def get_metabolites(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    superclass: Optional[str] = None,
    class_name: Optional[str] = None,
    subclass: Optional[str] = None,
    status: Optional[MetaboliteStatus] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """Get paginated list of metabolites with optional filters."""
    service = MetaboliteService(db)
    items, total = await service.get_all(
        page=page,
        per_page=per_page,
        superclass=superclass,
        class_name=class_name,
        subclass=subclass,
        status=status,
        search=search,
    )

    pages = math.ceil(total / per_page) if total > 0 else 0

    return MetaboliteListResponse(
        items=items,
        total=total,
        page=page,
        per_page=per_page,
        pages=pages,
    )


@router.get("/classifications", response_model=ClassificationResponse)
async def get_classifications(db: AsyncSession = Depends(get_db)):
    """Get classification hierarchy for filters."""
    service = MetaboliteService(db)
    result = await service.get_classifications()
    return ClassificationResponse(**result)


@router.get("/search/mass", response_model=MetaboliteListResponse)
async def search_by_mass(
    mass: float = Query(..., gt=0),
    tolerance: float = Query(0.01, ge=0, le=1),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Search metabolites by exact mass with tolerance."""
    service = MetaboliteService(db)
    items, total = await service.search_by_mass(
        mass=mass, tolerance=tolerance, page=page, per_page=per_page
    )

    pages = math.ceil(total / per_page) if total > 0 else 0

    return MetaboliteListResponse(
        items=items,
        total=total,
        page=page,
        per_page=per_page,
        pages=pages,
    )


@router.get("/search/formula", response_model=MetaboliteListResponse)
async def search_by_formula(
    formula: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Search metabolites by chemical formula."""
    service = MetaboliteService(db)
    items, total = await service.search_by_formula(
        formula=formula, page=page, per_page=per_page
    )

    pages = math.ceil(total / per_page) if total > 0 else 0

    return MetaboliteListResponse(
        items=items,
        total=total,
        page=page,
        per_page=per_page,
        pages=pages,
    )


@router.get("/{metabolite_id}", response_model=MetaboliteResponse)
async def get_metabolite(
    metabolite_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get a single metabolite by ID."""
    service = MetaboliteService(db)
    metabolite = await service.get_by_id(metabolite_id)
    if not metabolite:
        raise HTTPException(status_code=404, detail="Metabolite not found")
    return metabolite


@router.post("", response_model=MetaboliteResponse, status_code=201)
async def create_metabolite(
    data: MetaboliteCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a new metabolite."""
    service = MetaboliteService(db)

    # Check if metabolite_id already exists
    existing = await service.get_by_metabolite_id(data.metabolite_id)
    if existing:
        raise HTTPException(
            status_code=400, detail=f"Metabolite with ID {data.metabolite_id} already exists"
        )

    return await service.create(data)


@router.put("/{metabolite_id}", response_model=MetaboliteResponse)
async def update_metabolite(
    metabolite_id: int,
    data: MetaboliteUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update an existing metabolite."""
    service = MetaboliteService(db)
    metabolite = await service.update(metabolite_id, data)
    if not metabolite:
        raise HTTPException(status_code=404, detail="Metabolite not found")
    return metabolite


@router.delete("/{metabolite_id}", status_code=204)
async def delete_metabolite(
    metabolite_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Delete a metabolite."""
    service = MetaboliteService(db)
    success = await service.delete(metabolite_id)
    if not success:
        raise HTTPException(status_code=404, detail="Metabolite not found")


@router.post("/batch-delete", response_model=dict)
async def batch_delete_metabolites(
    ids: list[int],
    db: AsyncSession = Depends(get_db),
):
    """Batch delete metabolites by IDs."""
    service = MetaboliteService(db)
    deleted_count = 0
    for mid in ids:
        if await service.delete(mid):
            deleted_count += 1
    return {"deleted": deleted_count, "total": len(ids)}
