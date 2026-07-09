from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.agent.graph import run_agent_chat
from app.agent.session_store import get_session
from app.database import get_db
from app.schemas.interaction import ChatRequest, ChatResponse, InteractionOut, LogInteractionInput
from app.services.interaction_service import create_interaction

router = APIRouter(prefix="/api")


@router.post("/agent/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)) -> ChatResponse:
    try:
        result = run_agent_chat(db, request.session_id, request.message.strip())
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return ChatResponse(**result)


@router.post("/interactions/manual", response_model=InteractionOut)
def create_manual_interaction(request: LogInteractionInput, db: Session = Depends(get_db)) -> InteractionOut:
    try:
        interaction = create_interaction(
            db,
            hcp_id=request.hcp_id,
            hcp_name=request.hcp_name,
            interaction_type=request.interaction_type,
            interaction_date=request.interaction_date,
            interaction_time=request.interaction_time,
            attendees=request.attendees,
            topics_discussed=request.topics_discussed,
            sentiment=request.sentiment,
            materials_shared=request.materials_shared,
            samples_distributed=request.samples_distributed,
        )
        if request.session_id:
            get_session(request.session_id).current_interaction_id = interaction.id
            if interaction.hcp:
                get_session(request.session_id).selected_hcp_id = interaction.hcp.id
        return interaction
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
