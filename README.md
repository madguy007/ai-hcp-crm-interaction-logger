# ai-hcp-crm-interaction-logger

An AI-first Customer Relationship Management MVP for life-science field representatives. The app implements a "Log HCP Interaction" screen where the representative can use the AI Assistant chat as the primary workflow or fill the structured CRM form manually.

[Live App](https://ai-hcp-crm-interaction-logger.vercel.app/) | [Backend Health](https://ai-hcp-crm-interaction-logger-api.onrender.com/api/health)

![Reference UI](reference/target-ui.png)

## Key Behaviour

- Split-screen UI: structured CRM form on the left, AI Assistant chat on the right.
- The frontend sends only `session_id` and natural-language `message`.
- LangGraph + Groq choose and execute tools; the frontend never selects tools.
- PostgreSQL persists HCPs, interactions, materials, samples, and follow-ups.
- Edit requests use PATCH semantics so unspecified fields remain unchanged.

## Technology Stack

- Frontend: React, Redux Toolkit, Vite, Inter font
- Backend: Python, FastAPI, SQLAlchemy, Pydantic
- Agent: LangGraph
- LLM: Groq, deployed with `llama-3.3-70b-versatile` after `gemma2-9b-it` decommissioning
- Database: PostgreSQL

## Architecture Overview

The React AI Assistant dispatches chat messages through Redux to `POST /api/agent/chat`. FastAPI passes the message and session context to a LangGraph agent. Groq selects one or more registered tools, tools call business services, services query or mutate PostgreSQL, and the full current interaction is returned to Redux. The left form rerenders from `currentInteraction`. Manual structured form saves use `POST /api/interactions/manual` and also sync the current session interaction.

See [docs/architecture.md](docs/architecture.md) for the full flow.

## LangGraph Tools

- `search_hcp`: Searches seeded HCP records by name, specialty, and city.
- `log_interaction`: Creates and persists a structured interaction.
- `edit_interaction`: Partially updates only explicitly supplied fields.
- `add_material_sample`: Appends materials and samples while preserving existing values.
- `create_follow_up`: Creates a follow-up tied to the current interaction and HCP.

## Database Model

Tables: `hcps`, `interactions`, `materials`, `interaction_materials`, `interaction_samples`, and `follow_ups`. Interaction attendees and topics use JSON-compatible columns, with PostgreSQL JSONB in production.

## Repository Structure

```text
backend/
  app/api/              FastAPI routes
  app/agent/            LangGraph graph, prompts, tools, session context
  app/models/           SQLAlchemy models
  app/schemas/          Pydantic schemas
  app/services/         Business/database logic
  tests/                Backend service tests
  seed.py               Idempotent seed script
frontend/
  src/app/              Redux store
  src/components/       CRM and chat UI
  src/features/         Redux slices
  src/services/         API client
docs/
reference/
```

## Prerequisites

- Python 3.10+
- Node.js 18+
- PostgreSQL
- Groq API key

## Environment Variables

Create `backend/.env` from `backend/.env.example`:

```env
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/hcp_crm
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile
FRONTEND_ORIGIN=http://localhost:5173
```

Create `frontend/.env` from `frontend/.env.example`:

```env
VITE_API_BASE_URL=http://localhost:8000
```

Never commit real `.env` files or Groq keys.

## PostgreSQL Setup

Create a local database named `hcp_crm`, then set `DATABASE_URL` to point at it.

## Backend Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python seed.py
uvicorn app.main:app --reload
```

Health check:

```bash
curl http://localhost:8000/api/health
```

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## Seed Command

```bash
cd backend
python seed.py
```

The seed script is safe to rerun and loads four HCPs plus four materials.

## Demo Prompts

1. "Find Dr. Anjali Sharma, a cardiologist in Pune."
2. "Log a meeting with Dr. Anjali Sharma today at 2:30 PM. We discussed CardioX efficacy and dosage. She was positive about the clinical results and I shared the efficacy brochure."
3. "Actually the sentiment was neutral, not positive."
4. "Also add the CardioX safety brochure and 3 CardioX starter samples."
5. "Create a follow-up for next Friday to discuss CardioX safety data."

## Testing Commands

```bash
cd backend
pytest
```

```bash
cd frontend
npm run lint
npm run build
```

## Known MVP Limitations

- Session context is stored in process memory, which is suitable for this assessment MVP but not for multi-instance deployment.
- Live agent behavior requires a valid Groq API key.
- The UI does not implement authentication, manual HCP management, voice transcription, or calendar integrations.
