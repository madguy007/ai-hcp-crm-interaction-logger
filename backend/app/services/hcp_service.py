from __future__ import annotations

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from app.models import HCP


def search_hcps(db: Session, name: str | None = None, specialty: str | None = None, city: str | None = None) -> list[HCP]:
    stmt: Select[tuple[HCP]] = select(HCP)
    if name:
        stmt = stmt.where(HCP.name.ilike(f"%{name.strip()}%"))
    if specialty:
        stmt = stmt.where(HCP.specialty.ilike(f"%{specialty.strip()}%"))
    if city:
        stmt = stmt.where(HCP.city.ilike(f"%{city.strip()}%"))
    return list(db.scalars(stmt.order_by(HCP.name)).all())


def resolve_hcp(db: Session, hcp_id: int | None = None, hcp_name: str | None = None) -> HCP | None:
    if hcp_id:
        return db.get(HCP, hcp_id)
    if hcp_name:
        matches = search_hcps(db, name=hcp_name)
        return matches[0] if matches else None
    return None
