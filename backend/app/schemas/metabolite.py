from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from app.models.metabolite import MetaboliteStatus


class MetaboliteBase(BaseModel):
    """Base schema for metabolite data."""
    name: str = Field(..., min_length=1, max_length=500)
    smiles: Optional[str] = None
    formula: Optional[str] = None
    exact_mass: Optional[float] = None
    frequency: int = 0
    hmdb_id: Optional[str] = None
    status: MetaboliteStatus = MetaboliteStatus.DETECTED
    superclass: Optional[str] = None
    class_name: Optional[str] = None
    subclass: Optional[str] = None
    description: Optional[str] = None


class MetaboliteCreate(MetaboliteBase):
    """Schema for creating a metabolite."""
    metabolite_id: str = Field(..., min_length=1, max_length=50)


class MetaboliteUpdate(BaseModel):
    """Schema for updating a metabolite."""
    name: Optional[str] = Field(None, min_length=1, max_length=500)
    smiles: Optional[str] = None
    formula: Optional[str] = None
    exact_mass: Optional[float] = None
    frequency: Optional[int] = None
    hmdb_id: Optional[str] = None
    status: Optional[MetaboliteStatus] = None
    superclass: Optional[str] = None
    class_name: Optional[str] = None
    subclass: Optional[str] = None
    description: Optional[str] = None


class MetaboliteResponse(MetaboliteBase):
    """Schema for metabolite response."""
    id: int
    metabolite_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MetaboliteListResponse(BaseModel):
    """Schema for paginated metabolite list."""
    items: list[MetaboliteResponse]
    total: int
    page: int
    per_page: int
    pages: int


class ClassificationItem(BaseModel):
    """Single classification item."""
    name: str
    count: int


class ClassificationResponse(BaseModel):
    """Schema for classification hierarchy."""
    superclasses: list[ClassificationItem]
    classes: list[ClassificationItem]
    subclasses: list[ClassificationItem]


class MassSearchParams(BaseModel):
    """Parameters for mass search."""
    mass: float = Field(..., gt=0)
    tolerance: float = Field(default=0.01, ge=0, le=1)


class FormulaSearchParams(BaseModel):
    """Parameters for formula search."""
    formula: str = Field(..., min_length=1)
