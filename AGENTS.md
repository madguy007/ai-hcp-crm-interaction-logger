# Project Rules

- React and Redux Toolkit are mandatory for the frontend.
- FastAPI is mandatory for the backend.
- LangGraph is mandatory for the AI workflow.
- Groq is mandatory as the LLM provider.
- `gemma2-9b-it` is the primary configured model through `GROQ_MODEL`.
- PostgreSQL is mandatory for the application database.
- The left CRM form supports manual structured entry, while AI chat remains the primary workflow.
- The frontend must never select or send tool names.
- Do not use regex, keyword matching, or if/else routing as a substitute for LLM tool selection.
- The five required tools are `search_hcp`, `log_interaction`, `edit_interaction`, `add_material_sample`, and `create_follow_up`.
- `edit_interaction` must use PATCH semantics and preserve unspecified fields.
- Multi-turn session context is required so corrections can target the current interaction.
- Run backend tests, frontend lint, and frontend build before completion.
