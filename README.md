# AI-First HCP CRM Module

A next-generation, AI-powered CRM interface designed for Life Science representatives. Instead of manually filling out tedious forms, reps can simply type or speak naturally into an AI assistant, which intelligently extracts entities, queries databases, and populates the CRM in real-time.

## Live URL

[Visit the Live Demo](ai-hcp.netlify.app)

## 🌟 Key Features

*   **Agentic Form Filling:** A LangGraph agent powered by Groq's `Llama-3.3` extracts complex intents (Sentiment, Topics, Follow-ups, Attendees) from natural language and instantly updates the React UI.
*   **🎙️ Voice Note to Text:** Built-in microphone support. Speak your interaction notes, and the system securely records and transcribes it instantly using Groq's `Whisper-large-v3` AI model.
*   **🧠 Smart Auto-Onboarding:** If you log a meeting with a brand new doctor, the AI automatically detects they are missing from the directory and performs an SQL `INSERT` to onboard them into the Postgres database on the fly.
*   **🗄️ Real-Time Database Querying:** Reps can ask the chat to "Search the directory for Dr. Smith" or "Find available marketing materials", and the LangChain agent will execute live SQLAlchemy queries against the Neon Postgres database.
*   **✂️ Surgical Editing:** Made a mistake? Tell the AI to "Change the location to Boston" and it will surgically execute an SQL `UPDATE` to correct the exact database record without wiping the rest of the form.

---

## 🛠️ Tech Stack

*   **Frontend:** React, Vite, Redux Toolkit, Vanilla CSS (Glassmorphism design), HTML5 MediaRecorder API.
*   **Backend:** FastAPI (Python), SQLAlchemy.
*   **AI Framework:** LangGraph, LangChain, Groq SDK.
*   **Database:** PostgreSQL (optimized for Neon Serverless).

---

## 🚀 How to Run Locally

### 1. Prerequisites
You will need Node.js (for the frontend) and Python 3.10+ (for the backend). 

### 2. Setup the Backend (FastAPI)
1. Navigate to the backend directory:
   ```bash
   cd hcp-crm-api
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure your Environment Variables. Create a `.env` file in the `hcp-crm-api` directory:
   ```env
   # Your Groq API Key for Llama-3 and Whisper
   GROQ_API_KEY=gsk_your_api_key_here
   
   # Your Neon PostgreSQL Connection String
   DATABASE_URL=postgresql://<user>:<password>@<neon-endpoint>.aws.neon.tech/neondb
   ```
5. Start the backend server:
   ```bash
   uvicorn main:app --reload
   ```
   *(Note: Upon startup, SQLAlchemy will automatically connect to your DB, create the tables, and seed them with initial test data).*

### 3. Setup the Frontend (React/Vite)
1. Open a new terminal and navigate to the frontend directory:
   ```bash
   cd hcp-crm-client
   ```
2. Install the dependencies:
   ```bash
   npm install
   ```
3. Configure your Environment Variables. Create a `.env` file in the `hcp-crm-client` directory:
   ```env
   # Point the frontend to your local FastAPI server
   VITE_API_URL=http://localhost:8000
   ```
4. Start the development server:
   ```bash
   npm run dev
   ```
5. Open your browser to `http://localhost:5173`.

### 4. Run Everything via Docker (Alternative)
If you prefer not to install Node or Python locally, you can spin up the entire full-stack application instantly using Docker.

1. Ensure you have Docker and Docker Compose installed.
2. In the root directory of the project, create a `.env` file and add your keys:
   ```env
   GROQ_API_KEY=gsk_your_api_key_here
   DATABASE_URL=postgresql://<user>:<password>@<neon-endpoint>.aws.neon.tech/neondb
   VITE_API_URL=http://localhost:8000
   ```
3. Run the following command:
   ```bash
   docker compose up --build
   ```
This will automatically build the React frontend and FastAPI backend containers and link them together. You can then access the app at `http://localhost:5173`.

---

## 🌍 How to Deploy

The project is fully pre-configured for modern cloud deployment.

### Deploying the Backend (Render or Railway)
The backend is containerized. A `Dockerfile` and `docker-compose.yml` are included in the root directory.
1. Connect your GitHub repository to Render (or your preferred platform).
2. Choose **Docker** as the environment.
3. Add the `GROQ_API_KEY`, `DATABASE_URL`, and `ALLOWED_ORIGINS` (pointing to your Netlify URL) to the deployment environment variables.
4. Render will automatically build the Dockerfile, expose the dynamic `$PORT`, and deploy your FastAPI service.

### Deploying the Frontend (Netlify or Vercel)
The frontend is a static Vite build.
1. Connect your GitHub repository to Netlify.
2. Set the build command to `npm run build` and the publish directory to `dist`.
3. Add the `VITE_API_URL` environment variable pointing to your newly deployed Render backend URL.
4. Deploy!

---

## 📚 Documentation & Testing
Check the `docs/` folder for:
*   `ARCHITECTURE.md` - In-depth technical breakdown of the LangGraph tools and DB schemas.
*   `TEST_CASES.md` - Copy-pasteable UI prompts to test all edge cases (Basic logging, DB querying, Auto-onboarding, Surgical editing).
