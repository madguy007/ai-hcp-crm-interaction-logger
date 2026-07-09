
# Architecture

```text
Field Representative
        |
        v
React AI Assistant
        |
        v
Redux Chat State
        |
        v
POST /api/agent/chat
        |
        v
FastAPI
        |
        v
LangGraph Agent
        |
        v
Groq gemma2-9b-it
        |
        v
LLM selects registered tool
        |
        v
Tool invokes business service
        |
        v
PostgreSQL mutation/query
        |
        v
Full current interaction returned
        |
        v
FastAPI response
        |
        v
Redux currentInteraction updated
        |
        v
Left CRM form rerenders
```

The frontend owns presentation state only. It sends `session_id` and the user's natural-language message to `/api/agent/chat`; it does not send a tool name. The backend adds session context, including the current interaction id and current date, then invokes a LangGraph `StateGraph`.

The structured form also supports direct manual entry through `POST /api/interactions/manual`. That endpoint uses the same service layer and updates the session's current interaction so later chat corrections can refer to the manually saved record.

The graph uses a Groq chat model configured by `GROQ_MODEL`, with all five tools bound for model tool calling. Tool execution is handled through `ToolNode`, and the graph returns to the model after tool execution so the assistant can summarize the completed action.

Partial edit semantics live in `interaction_service.edit_interaction`. The service loads the existing interaction and applies only the supplied fields. Fields omitted by the model remain unchanged, which is required for short corrections such as "Actually the sentiment was neutral."
