from __future__ import annotations

from datetime import date

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition
from sqlalchemy.orm import Session

from app.agent.prompts import SYSTEM_PROMPT
from app.agent.session_store import get_session
from app.agent.state import AgentState
from app.agent.tools import TOOLS, runtime
from app.config import get_settings
from app.services.interaction_service import serialize_interaction


def _build_graph():
    settings = get_settings()
    llm = ChatGroq(api_key=settings.groq_api_key, model=settings.groq_model, temperature=0)
    model_with_tools = llm.bind_tools(TOOLS)

    def assistant_node(state: AgentState) -> AgentState:
        return {"messages": [model_with_tools.invoke(state["messages"])]}

    builder = StateGraph(AgentState)
    builder.add_node("agent", assistant_node)
    builder.add_node("tools", ToolNode(TOOLS))
    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", tools_condition, {"tools": "tools", END: END})
    builder.add_edge("tools", "agent")
    return builder.compile()


def run_agent_chat(db: Session, session_id: str, user_message: str) -> dict:
    if not get_settings().groq_api_key:
        raise RuntimeError("GROQ_API_KEY is not configured.")

    session = get_session(session_id)
    runtime.db = db
    runtime.session_id = session_id
    runtime.current_interaction_id = session.current_interaction_id
    runtime.selected_hcp_id = session.selected_hcp_id
    runtime.tools_used = []

    context = (
        f"Current date: {date.today().isoformat()}.\n"
        f"Current interaction id: {session.current_interaction_id or 'none'}.\n"
        f"Selected HCP id: {session.selected_hcp_id or 'none'}."
    )
    messages = [SystemMessage(content=SYSTEM_PROMPT), SystemMessage(content=context), *session.messages, HumanMessage(content=user_message)]
    graph = _build_graph()
    result = graph.invoke({"messages": messages})
    all_messages = result["messages"]
    final_message = next((msg for msg in reversed(all_messages) if isinstance(msg, AIMessage)), None)

    session.messages = [msg for msg in all_messages if not isinstance(msg, SystemMessage)][-20:]
    session.current_interaction_id = runtime.current_interaction_id
    session.selected_hcp_id = runtime.selected_hcp_id

    interaction = None
    if session.current_interaction_id:
        interaction = serialize_interaction(db, session.current_interaction_id)

    runtime.db = None
    return {
        "message": final_message.content if final_message else "Request completed.",
        "tools_used": list(dict.fromkeys(runtime.tools_used)),
        "interaction": interaction,
    }
