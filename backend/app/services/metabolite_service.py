from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from sqlalchemy.orm import selectinload
from typing import Optional
from app.models.metabolite import Metabolite, MetaboliteStatus
from app.schemas.metabolite import MetaboliteCreate, MetaboliteUpdate


class MetaboliteService:
    """Service class for metabolite operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all(
        self,
        page: int = 1,
        per_page: int = 20,
        superclass: Optional[str] = None,
        class_name: Optional[str] = None,
        subclass: Optional[str] = None,
        status: Optional[MetaboliteStatus] = None,
        search: Optional[str] = None,
    ) -> tuple[list[Metabolite], int]:
        """Get paginated list of metabolites with optional filters."""
        query = select(Metabolite)

        # Apply filters
        conditions = []
        if superclass:
            conditions.append(Metabolite.superclass == superclass)
        if class_name:
            conditions.append(Metabolite.class_name == class_name)
        if subclass:
            conditions.append(Metabolite.subclass == subclass)
        if status:
            conditions.append(Metabolite.status == status)
        if search:
            search_term = f"%{search}%"
            conditions.append(
                or_(
                    Metabolite.name.ilike(search_term),
                    Metabolite.metabolite_id.ilike(search_term),
                    Metabolite.hmdb_id.ilike(search_term),
                    Metabolite.formula.ilike(search_term),
                )
            )

        if conditions:
            query = query.where(and_(*conditions))

        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total = await self.db.scalar(count_query) or 0

        # Apply pagination
        offset = (page - 1) * per_page
        query = query.offset(offset).limit(per_page).order_by(Metabolite.id)

        result = await self.db.execute(query)
        items = list(result.scalars().all())

        return items, total

    async def get_by_id(self, metabolite_id: int) -> Optional[Metabolite]:
        """Get a metabolite by ID."""
        query = select(Metabolite).where(Metabolite.id == metabolite_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_by_metabolite_id(self, metabolite_id: str) -> Optional[Metabolite]:
        """Get a metabolite by metabolite_id string."""
        query = select(Metabolite).where(Metabolite.metabolite_id == metabolite_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def create(self, data: MetaboliteCreate) -> Metabolite:
        """Create a new metabolite."""
        metabolite = Metabolite(**data.model_dump())
        self.db.add(metabolite)
        await self.db.commit()
        await self.db.refresh(metabolite)
        return metabolite

    async def update(self, metabolite_id: int, data: MetaboliteUpdate) -> Optional[Metabolite]:
        """Update an existing metabolite."""
        metabolite = await self.get_by_id(metabolite_id)
        if not metabolite:
            return None

        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(metabolite, field, value)

        await self.db.commit()
        await self.db.refresh(metabolite)
        return metabolite

    async def delete(self, metabolite_id: int) -> bool:
        """Delete a metabolite."""
        metabolite = await self.get_by_id(metabolite_id)
        if not metabolite:
            return False

        await self.db.delete(metabolite)
        await self.db.commit()
        return True

    async def search_by_mass(
        self, mass: float, tolerance: float = 0.01, page: int = 1, per_page: int = 20
    ) -> tuple[list[Metabolite], int]:
        """Search metabolites by exact mass with tolerance."""
        min_mass = mass - tolerance
        max_mass = mass + tolerance

        query = select(Metabolite).where(
            and_(
                Metabolite.exact_mass >= min_mass,
                Metabolite.exact_mass <= max_mass,
            )
        )

        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total = await self.db.scalar(count_query) or 0

        # Apply pagination
        offset = (page - 1) * per_page
        query = query.offset(offset).limit(per_page).order_by(
            func.abs(Metabolite.exact_mass - mass)
        )

        result = await self.db.execute(query)
        items = list(result.scalars().all())

        return items, total

    async def search_by_formula(
        self, formula: str, page: int = 1, per_page: int = 20
    ) -> tuple[list[Metabolite], int]:
        """Search metabolites by chemical formula."""
        query = select(Metabolite).where(Metabolite.formula.ilike(f"%{formula}%"))

        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total = await self.db.scalar(count_query) or 0

        # Apply pagination
        offset = (page - 1) * per_page
        query = query.offset(offset).limit(per_page).order_by(Metabolite.formula)

        result = await self.db.execute(query)
        items = list(result.scalars().all())

        return items, total

    async def get_classifications(self) -> dict:
        """Get classification hierarchy with counts."""
        # Get superclasses
        superclass_query = (
            select(Metabolite.superclass, func.count(Metabolite.id).label("count"))
            .where(Metabolite.superclass.isnot(None))
            .group_by(Metabolite.superclass)
            .order_by(func.count(Metabolite.id).desc())
        )
        superclass_result = await self.db.execute(superclass_query)
        superclasses = [
            {"name": row[0], "count": row[1]} for row in superclass_result.fetchall()
        ]

        # Get classes
        class_query = (
            select(Metabolite.class_name, func.count(Metabolite.id).label("count"))
            .where(Metabolite.class_name.isnot(None))
            .group_by(Metabolite.class_name)
            .order_by(func.count(Metabolite.id).desc())
        )
        class_result = await self.db.execute(class_query)
        classes = [{"name": row[0], "count": row[1]} for row in class_result.fetchall()]

        # Get subclasses
        subclass_query = (
            select(Metabolite.subclass, func.count(Metabolite.id).label("count"))
            .where(Metabolite.subclass.isnot(None))
            .group_by(Metabolite.subclass)
            .order_by(func.count(Metabolite.id).desc())
        )
        subclass_result = await self.db.execute(subclass_query)
        subclasses = [
            {"name": row[0], "count": row[1]} for row in subclass_result.fetchall()
        ]

        return {
            "superclasses": superclasses,
            "classes": classes,
            "subclasses": subclasses,
        }
