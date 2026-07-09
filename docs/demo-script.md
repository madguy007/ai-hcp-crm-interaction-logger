# Demo Script

## 1. Task Understanding

This is an AI-first CRM interaction logging screen for life-science field representatives. The main workflow is conversational: the representative describes the HCP interaction in natural language, and the backend LangGraph agent uses Groq to decide which CRM tool should run. The structured form also supports manual entry for users who prefer direct CRM data entry.

## 2. Frontend Walkthrough

Show the split-screen layout. The left panel is the "Log HCP Interaction" CRM form. The right panel is the AI Assistant chat. Point out that chat is the primary AI-first workflow, while the form can also be filled manually and saved.

## 3. Tool Demonstration

1. Send: "Find Dr. Anjali Sharma, a cardiologist in Pune."
   - Point out `search_hcp` in the tool badge.
   - Explain that the selected HCP is remembered in session context.

2. Send: "Log a meeting with Dr. Anjali Sharma today at 2:30 PM. We discussed CardioX efficacy and dosage. She was positive about the clinical results and I shared the efficacy brochure."
   - Point out `log_interaction`.
   - Show the left form populating automatically.

3. Send: "Actually the sentiment was neutral, not positive."
   - Point out `edit_interaction`.
   - Explicitly show that only Sentiment changed and the HCP, date, time, topics, and materials remained intact.

4. Send: "Also add the CardioX safety brochure and 3 CardioX starter samples."
   - Point out `add_material_sample`.
   - Show that the existing efficacy brochure remains and the safety brochure and samples are appended.

5. Send: "Create a follow-up for next Friday to discuss CardioX safety data."
   - Point out `create_follow_up`.
   - Show Follow-up Required, Follow-up Date, and Next Action in the left panel.

## 4. Technical Explanation

Briefly show the backend folders: models, schemas, services, and agent. Explain that the LangGraph graph binds five tools to the Groq model and captures actual invoked tool names from execution. The service layer performs validation and persistence with SQLAlchemy and PostgreSQL.

Briefly show the frontend Redux slices. The chat slice sends the request and records messages. The interaction slice stores the full current interaction from the backend, and the form rerenders from Redux.

## 5. Closing

Summarize that the MVP demonstrates natural-language HCP search, interaction logging, partial corrections, material/sample appends, follow-up creation, PostgreSQL persistence, Redux synchronization, and optional manual structured entry.
