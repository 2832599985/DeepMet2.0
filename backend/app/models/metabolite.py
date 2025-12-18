from sqlalchemy import Column, Integer, String, Float, Text, DateTime, Enum as SQLEnum, Index
from sqlalchemy.sql import func
from app.database import Base
import enum


class MetaboliteStatus(str, enum.Enum):
    """Status of metabolite detection."""
    QUANTIFIED = "quantified"
    DETECTED = "detected"
    EXPECTED = "expected"


class Metabolite(Base):
    """Metabolite database model."""

    __tablename__ = "metabolites"

    id = Column(Integer, primary_key=True, autoincrement=True)
    metabolite_id = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(500), nullable=False, index=True)
    smiles = Column(Text, nullable=True)
    formula = Column(String(100), nullable=True, index=True)
    exact_mass = Column(Float, nullable=True, index=True)
    frequency = Column(Integer, default=0)
    hmdb_id = Column(String(20), nullable=True, index=True)
    status = Column(SQLEnum(MetaboliteStatus), default=MetaboliteStatus.DETECTED)

    # Classification hierarchy
    superclass = Column(String(200), nullable=True, index=True)
    class_name = Column(String(200), nullable=True, index=True)
    subclass = Column(String(200), nullable=True, index=True)

    # Additional info
    description = Column(Text, nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Indexes for search optimization
    __table_args__ = (
        Index("ix_metabolites_mass_search", "exact_mass"),
        Index("ix_metabolites_classification", "superclass", "class_name", "subclass"),
    )

    def __repr__(self):
        return f"<Metabolite {self.metabolite_id}: {self.name}>"
