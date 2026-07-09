from __future__ import annotations

from datetime import date, time
from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator


class HCPSummary(BaseModel):
    id: int
    name: str
    specialty: Optional[str] = None
    city: Optional[str] = None
    organization: Optional[str] = None

    model_config = {"from_attributes": True}


class SampleOut(BaseModel):
    product_name: str
    quantity: int


class FollowUpOut(BaseModel):
    id: int
    due_date: date
    purpose: str
    status: str

    model_config = {"from_attributes": True}


class InteractionOut(BaseModel):
    id: int
    hcp: Optional[HCPSummary] = None
    interaction_type: Optional[str] = None
    interaction_date: Optional[date] = None
    interaction_time: Optional[time] = None
    attendees: list[str] = Field(default_factory=list)
    topics_discussed: list[str] = Field(default_factory=list)
    sentiment: Optional[str] = None
    materials_shared: list[str] = Field(default_factory=list)
    samples_distributed: list[SampleOut] = Field(default_factory=list)
    follow_up: Optional[FollowUpOut] = None


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1)
    message: str = Field(min_length=1)


class ChatResponse(BaseModel):
    message: str
    tools_used: list[str] = Field(default_factory=list)
    interaction: Optional[InteractionOut] = None


class LogInteractionInput(BaseModel):
    session_id: Optional[str] = None
    hcp_id: Optional[int] = None
    hcp_name: Optional[str] = None
    interaction_type: Optional[str] = "Meeting"
    interaction_date: Optional[date] = None
    interaction_time: Optional[time] = None
    attendees: list[str] = Field(default_factory=list)
    topics_discussed: list[str] = Field(default_factory=list)
    sentiment: Optional[str] = None
    materials_shared: list[str] = Field(default_factory=list)
    samples_distributed: list[SampleOut] = Field(default_factory=list)


class EditInteractionInput(BaseModel):
    interaction_id: int
    updates: dict[str, Any]


class AddMaterialSampleInput(BaseModel):
    interaction_id: int
    materials: list[str] = Field(default_factory=list)
    samples: list[SampleOut] = Field(default_factory=list)

    @field_validator("samples")
    @classmethod
    def validate_quantities(cls, samples: list[SampleOut]) -> list[SampleOut]:
        for sample in samples:
            if sample.quantity <= 0:
                raise ValueError("Sample quantity must be greater than zero.")
        return samples


class CreateFollowUpInput(BaseModel):
    interaction_id: int
    due_date: date
    purpose: str = Field(min_length=1)
