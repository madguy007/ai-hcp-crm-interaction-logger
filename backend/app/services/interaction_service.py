from __future__ import annotations

from datetime import date, time
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import FollowUp, Interaction, InteractionMaterial, InteractionSample, Material
from app.schemas.interaction import FollowUpOut, HCPSummary, InteractionOut, SampleOut
from app.services.hcp_service import resolve_hcp


EDITABLE_FIELDS = {
    "hcp_id",
    "hcp_name",
    "interaction_type",
    "interaction_date",
    "interaction_time",
    "attendees",
    "topics_discussed",
    "sentiment",
}


def _load_interaction(db: Session, interaction_id: int) -> Interaction:
    interaction = db.scalar(
        select(Interaction)
        .where(Interaction.id == interaction_id)
        .options(
            selectinload(Interaction.hcp),
            selectinload(Interaction.materials).selectinload(InteractionMaterial.material),
            selectinload(Interaction.samples),
            selectinload(Interaction.follow_ups),
        )
    )
    if interaction is None:
        raise ValueError(f"Interaction {interaction_id} was not found.")
    return interaction


def serialize_interaction(db: Session, interaction_id: int) -> InteractionOut:
    interaction = _load_interaction(db, interaction_id)
    latest_follow_up = sorted(interaction.follow_ups, key=lambda item: item.created_at, reverse=True)[0] if interaction.follow_ups else None
    return InteractionOut(
        id=interaction.id,
        hcp=HCPSummary.model_validate(interaction.hcp) if interaction.hcp else None,
        interaction_type=interaction.interaction_type,
        interaction_date=interaction.interaction_date,
        interaction_time=interaction.interaction_time,
        attendees=interaction.attendees or [],
        topics_discussed=interaction.topics_discussed or [],
        sentiment=interaction.sentiment,
        materials_shared=[link.material.name for link in interaction.materials],
        samples_distributed=[SampleOut(product_name=sample.product_name, quantity=sample.quantity) for sample in interaction.samples],
        follow_up=FollowUpOut.model_validate(latest_follow_up) if latest_follow_up else None,
    )


def _get_or_create_material(db: Session, name: str) -> Material:
    normalized = name.strip()
    material = db.scalar(select(Material).where(Material.name.ilike(normalized)))
    if material:
        return material
    product_name = normalized.split()[0] if normalized else None
    material = Material(name=normalized, product_name=product_name)
    db.add(material)
    db.flush()
    return material


def _attach_materials(db: Session, interaction: Interaction, material_names: list[str]) -> None:
    existing = {link.material.name.lower() for link in interaction.materials if link.material}
    for name in material_names:
        if not name or name.strip().lower() in existing:
            continue
        material = _get_or_create_material(db, name)
        db.add(InteractionMaterial(interaction_id=interaction.id, material_id=material.id))
        existing.add(material.name.lower())


def _add_samples(db: Session, interaction: Interaction, samples: list[SampleOut]) -> None:
    for sample in samples:
        if sample.quantity <= 0:
            raise ValueError("Sample quantity must be greater than zero.")
        db.add(InteractionSample(interaction_id=interaction.id, product_name=sample.product_name.strip(), quantity=sample.quantity))


def create_interaction(
    db: Session,
    *,
    hcp_id: int | None = None,
    hcp_name: str | None = None,
    interaction_type: str | None = "Meeting",
    interaction_date: date | None = None,
    interaction_time: time | None = None,
    attendees: list[str] | None = None,
    topics_discussed: list[str] | None = None,
    sentiment: str | None = None,
    materials_shared: list[str] | None = None,
    samples_distributed: list[SampleOut] | None = None,
) -> InteractionOut:
    hcp = resolve_hcp(db, hcp_id=hcp_id, hcp_name=hcp_name)
    interaction = Interaction(
        hcp_id=hcp.id if hcp else None,
        interaction_type=interaction_type,
        interaction_date=interaction_date,
        interaction_time=interaction_time,
        attendees=attendees or [],
        topics_discussed=topics_discussed or [],
        sentiment=sentiment,
    )
    db.add(interaction)
    db.flush()
    interaction = _load_interaction(db, interaction.id)
    _attach_materials(db, interaction, materials_shared or [])
    _add_samples(db, interaction, samples_distributed or [])
    db.commit()
    return serialize_interaction(db, interaction.id)


def edit_interaction(db: Session, interaction_id: int, updates: dict[str, Any]) -> InteractionOut:
    interaction = _load_interaction(db, interaction_id)
    for field, value in updates.items():
        if field not in EDITABLE_FIELDS or value is None:
            continue
        if field == "hcp_name":
            hcp = resolve_hcp(db, hcp_name=str(value))
            if hcp is None:
                raise ValueError(f"HCP '{value}' was not found.")
            interaction.hcp_id = hcp.id
        elif field == "hcp_id":
            hcp = resolve_hcp(db, hcp_id=int(value))
            if hcp is None:
                raise ValueError(f"HCP id '{value}' was not found.")
            interaction.hcp_id = hcp.id
        else:
            setattr(interaction, field, value)
    db.commit()
    return serialize_interaction(db, interaction_id)


def add_material_sample(
    db: Session,
    interaction_id: int,
    materials: list[str] | None = None,
    samples: list[SampleOut] | None = None,
) -> InteractionOut:
    interaction = _load_interaction(db, interaction_id)
    _attach_materials(db, interaction, materials or [])
    _add_samples(db, interaction, samples or [])
    db.commit()
    return serialize_interaction(db, interaction_id)


def create_follow_up(db: Session, interaction_id: int, due_date: date, purpose: str) -> InteractionOut:
    interaction = _load_interaction(db, interaction_id)
    follow_up = FollowUp(interaction_id=interaction.id, hcp_id=interaction.hcp_id, due_date=due_date, purpose=purpose, status="Open")
    db.add(follow_up)
    db.commit()
    return serialize_interaction(db, interaction_id)
