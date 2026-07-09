from __future__ import annotations

from datetime import date
from typing import Optional

from langchain_core.tools import tool
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.schemas.interaction import SampleOut
from app.services import hcp_service, interaction_service


class ToolRuntime:
    db: Session | None = None
    session_id: str | None = None
    current_interaction_id: int | None = None
    selected_hcp_id: int | None = None
    tools_used: list[str] = []


runtime = ToolRuntime()


def _db() -> Session:
    if runtime.db is None:
        raise RuntimeError("Database session is not configured for this tool run.")
    return runtime.db


def _remember_tool(name: str) -> None:
    runtime.tools_used.append(name)


class SearchHCPArgs(BaseModel):
    name: Optional[str] = Field(default=None, description="Doctor or HCP name to search for.")
    specialty: Optional[str] = Field(default=None, description="Specialty such as Cardiology.")
    city: Optional[str] = Field(default=None, description="City such as Pune.")


class SampleArgs(BaseModel):
    product_name: str
    quantity: int


class LogInteractionArgs(BaseModel):
    hcp_id: Optional[int] = None
    hcp_name: Optional[str] = None
    interaction_type: Optional[str] = "Meeting"
    interaction_date: Optional[date] = None
    interaction_time: Optional[str] = Field(default=None, description="24-hour HH:MM time when available.")
    attendees: Optional[list[str]] = None
    topics_discussed: Optional[list[str]] = None
    sentiment: Optional[str] = None
    materials_shared: Optional[list[str]] = None
    samples_distributed: Optional[list[SampleArgs]] = None


class EditInteractionArgs(BaseModel):
    interaction_id: Optional[int] = Field(default=None, description="Use current_interaction_id from context if omitted.")
    updates: dict = Field(description="Only the explicitly requested fields to change.")


class AddMaterialSampleArgs(BaseModel):
    interaction_id: Optional[int] = None
    materials: Optional[list[str]] = None
    samples: Optional[list[SampleArgs]] = None


class CreateFollowUpArgs(BaseModel):
    interaction_id: Optional[int] = None
    due_date: date
    purpose: str


def _current_interaction_id(interaction_id: int | None) -> int:
    resolved = interaction_id or runtime.current_interaction_id
    if not resolved:
        raise ValueError("No current interaction exists for this request.")
    return resolved


def _parse_time(value: str | None):
    if not value:
        return None
    from datetime import time

    hour, minute = value.split(":")[:2]
    return time(hour=int(hour), minute=int(minute))


@tool("search_hcp", args_schema=SearchHCPArgs)
def search_hcp(name: Optional[str] = None, specialty: Optional[str] = None, city: Optional[str] = None) -> dict:
    """Search the HCP master database without creating records."""
    _remember_tool("search_hcp")
    matches = hcp_service.search_hcps(_db(), name=name, specialty=specialty, city=city)
    if matches:
        runtime.selected_hcp_id = matches[0].id
    return {
        "matches": [
            {
                "hcp_id": hcp.id,
                "name": hcp.name,
                "specialty": hcp.specialty,
                "city": hcp.city,
                "organization": hcp.organization,
            }
            for hcp in matches
        ]
    }


@tool("log_interaction", args_schema=LogInteractionArgs)
def log_interaction(
    hcp_id: Optional[int] = None,
    hcp_name: Optional[str] = None,
    interaction_type: Optional[str] = "Meeting",
    interaction_date: Optional[date] = None,
    interaction_time: Optional[str] = None,
    attendees: Optional[list[str]] = None,
    topics_discussed: Optional[list[str]] = None,
    sentiment: Optional[str] = None,
    materials_shared: Optional[list[str]] = None,
    samples_distributed: Optional[list[SampleArgs]] = None,
) -> dict:
    """Create and persist a structured HCP interaction."""
    _remember_tool("log_interaction")
    effective_hcp_id = hcp_id or runtime.selected_hcp_id
    result = interaction_service.create_interaction(
        _db(),
        hcp_id=effective_hcp_id,
        hcp_name=hcp_name,
        interaction_type=interaction_type,
        interaction_date=interaction_date,
        interaction_time=_parse_time(interaction_time),
        attendees=attendees or [],
        topics_discussed=topics_discussed or [],
        sentiment=sentiment,
        materials_shared=materials_shared or [],
        samples_distributed=[SampleOut(**sample.model_dump()) for sample in samples_distributed or []],
    )
    runtime.current_interaction_id = result.id
    return result.model_dump(mode="json")


@tool("edit_interaction", args_schema=EditInteractionArgs)
def edit_interaction(interaction_id: Optional[int] = None, updates: Optional[dict] = None) -> dict:
    """Partially update only the supplied fields on the current interaction."""
    _remember_tool("edit_interaction")
    result = interaction_service.edit_interaction(_db(), _current_interaction_id(interaction_id), updates or {})
    runtime.current_interaction_id = result.id
    return result.model_dump(mode="json")


@tool("add_material_sample", args_schema=AddMaterialSampleArgs)
def add_material_sample(
    interaction_id: Optional[int] = None,
    materials: Optional[list[str]] = None,
    samples: Optional[list[SampleArgs]] = None,
) -> dict:
    """Append materials and samples to the current interaction."""
    _remember_tool("add_material_sample")
    result = interaction_service.add_material_sample(
        _db(),
        _current_interaction_id(interaction_id),
        materials or [],
        [SampleOut(**sample.model_dump()) for sample in samples or []],
    )
    runtime.current_interaction_id = result.id
    return result.model_dump(mode="json")


@tool("create_follow_up", args_schema=CreateFollowUpArgs)
def create_follow_up(interaction_id: Optional[int] = None, due_date: Optional[date] = None, purpose: Optional[str] = None) -> dict:
    """Create a follow-up connected to the current interaction."""
    _remember_tool("create_follow_up")
    if due_date is None or not purpose:
        raise ValueError("Follow-up requires a due date and purpose.")
    result = interaction_service.create_follow_up(_db(), _current_interaction_id(interaction_id), due_date, purpose)
    runtime.current_interaction_id = result.id
    return result.model_dump(mode="json")


TOOLS = [search_hcp, log_interaction, edit_interaction, add_material_sample, create_follow_up]
