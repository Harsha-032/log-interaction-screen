# AI-First CRM HCP Module: Architecture & Technical Overview

## Project Structure
This repository contains a full-stack AI-first CRM designed to automate interaction logging for Life Science representatives using natural language. 

- **Frontend:** React + Vite + Redux
- **Backend:** FastAPI (Python)
- **AI Agent Framework:** LangGraph + LangChain
- **LLM Engine:** Groq (Llama-3.3-70b-versatile for chat, Whisper-large-v3 for audio)
- **Database:** PostgreSQL (Neon) via SQLAlchemy

## Core Systems

### 1. The LangGraph Agent (`hcp-crm-api/agent.py`)
The backend is driven by a LangGraph `create_react_agent` that uses tool-calling capabilities to interface between the user's natural language and the structured database/React UI.

The agent has access to 5 primary tools:
* `search_hcp_directory`: Queries the Postgres database to find doctors by name.
* `retrieve_marketing_materials`: Queries the Postgres database for available marketing assets.
* `log_interaction`: Extracts structured entities (Name, Type, Sentiment, Topics, etc.) from natural language, saves a permanent record to the `interactions` Postgres table, and instructs the React UI to update the visual form. If the doctor or material doesn't exist, it auto-onboards them.
* `edit_interaction`: Surgically overwrites specific incorrect form fields without wiping the rest of the form state.
* `schedule_follow_up`: Extracted tool to handle calendar/task scheduling intents.

### 2. The Database Schema (`hcp-crm-api/db.py`)
The application uses SQLAlchemy to connect to a Neon PostgreSQL database, utilizing three main tables:
* **`hcps`**: The directory of Healthcare Professionals (Name, Specialty, Location)
* **`materials`**: The repository of marketing assets (Name, Description)
* **`interactions`**: The historical log of all meetings and calls (Date, Time, Attendees, Topics, Sentiment, Outcomes).

### 3. Voice Note Integration (`/api/transcribe`)
The system features a completely custom, cross-browser compatible Voice-to-Text engine.
* **Frontend:** Uses the HTML5 `MediaRecorder` API to securely capture microphone audio into webm blobs.
* **Backend:** A dedicated FastAPI endpoint (`/api/transcribe`) accepts the multipart form audio upload and pipes it directly into Groq's `whisper-large-v3` AI model for instant, highly accurate transcription.

### 4. The React Frontend (`hcp-crm-client/src/`)
The frontend utilizes a split-screen design:
* **Left Panel:** A strictly read-only structured form visualizing the current `interactionSlice` Redux state.
* **Right Panel:** An AI chat interface. User messages are sent to the FastAPI backend, which returns both the AI's conversational response and a `form_updates` JSON object, which is then dispatched to Redux to dynamically colorize and populate the left panel.

## Deployment Strategy
* **Backend:** Containerized via Dockerfile, optimized for Render, utilizing dynamic `$PORT` and `.env` parsing.
* **Frontend:** Built via Vite (`npm run build`), deployed as static assets on Netlify. 
* **Security:** Configured with strict CORS origins whitelist via environment variables.
