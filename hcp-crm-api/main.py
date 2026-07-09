from fastapi import FastAPI, HTTPException, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, Optional
from langchain_core.messages import HumanMessage
from agent import get_agent
from dotenv import load_dotenv
import os
import json
from datetime import datetime
from groq import Groq

load_dotenv()

app = FastAPI()

# Secure CORS configuration using Environment Variables
allowed_origins_str = os.environ.get("ALLOWED_ORIGINS", "http://localhost:5173")
origins = [origin.strip() for origin in allowed_origins_str.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"status": "ok", "message": "HCP CRM Backend is healthy and running!"}

class ChatRequest(BaseModel):
    message: str
    current_state: Dict[str, Any]
    thread_id: str = "default_thread"

@app.post("/api/transcribe")
async def transcribe_audio(audio: UploadFile = File(...)):
    if not os.environ.get("GROQ_API_KEY"):
        raise HTTPException(status_code=500, detail="GROQ_API_KEY not found.")
    
    try:
        # Read the uploaded file into memory
        file_bytes = await audio.read()
        
        # Initialize the official Groq client
        client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
        
        # Whisper model requires a filename with an extension it recognizes
        # The browser usually sends a blob or webm file
        filename = audio.filename or "recording.webm"
        if not filename.endswith(('.mp3', '.mp4', '.mpeg', '.mpga', '.m4a', '.wav', '.webm')):
            filename = "recording.webm"
            
        transcription = client.audio.transcriptions.create(
            file=(filename, file_bytes),
            model="whisper-large-v3",
            response_format="json",
        )
        return {"text": transcription.text}
    except Exception as e:
        print(f"Transcription Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    if not os.environ.get("GROQ_API_KEY"):
        raise HTTPException(status_code=500, detail="GROQ_API_KEY not found in environment variables.")

    agent = get_agent()
    config = {"configurable": {"thread_id": request.thread_id}}
    
    current_time = datetime.now().strftime("%I:%M %p")
    current_date = datetime.now().strftime("%m/%d/%Y")
    
    # System prompt injection to ensure AI understands its role
    system_prompt = f"""You are an AI assistant for a life science CRM. Your job is to help the field representative log interactions with Healthcare Professionals (HCPs).
    You have tools to extract information, edit fields, search directories, find materials, and schedule follow-ups.
    When a user provides details about a meeting, use the `log_interaction` tool to extract all mentioned details. 
    If the user mentions "today" or does not specify a specific time, automatically extract and fill in the Date field as '{current_date}' and the Time field as '{current_time}'.
    IMPORTANT: When you successfully use the `log_interaction` tool, you MUST respond to the user with exactly this exact string and nothing else:
    "✅ **Interaction logged successfully!** The details (HCP Name, Date, Sentiment, and Materials) have been automatically populated based on your summary. Would you like me to suggest a specific follow-up action, such as scheduling a meeting?"
    When a user wants to correct a mistake, use the `edit_interaction` tool.
    Always respond with a concise, polite confirmation of what you did.
    """
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Current Form State: {json.dumps(request.current_state)}\n\nUser Message: {request.message}"}
    ]
    
    try:
        response = agent.invoke({"messages": messages}, config)
        
        ai_message = response["messages"][-1].content
        
        # Extract form updates from tool responses in the state
        form_updates = {}
        for msg in response["messages"]:
            if hasattr(msg, "tool_calls") and msg.tool_calls:
                pass # The tool was called
            elif hasattr(msg, "name") and msg.name in ["log_interaction", "edit_interaction"]:
                # This is a tool response message
                try:
                    tool_result = json.loads(msg.content)
                    if "updates" in tool_result:
                        form_updates.update(tool_result["updates"])
                except:
                    # Some tools might not return valid JSON if we didn't encode it properly,
                    # but our tools return dicts which Langchain stringifies.
                    # Let's parse stringified dict manually if json fails.
                    import ast
                    try:
                        tool_result = ast.literal_eval(msg.content)
                        if isinstance(tool_result, dict) and "updates" in tool_result:
                            form_updates.update(tool_result["updates"])
                    except:
                        pass
        
        return {
            "ai_message": ai_message,
            "form_updates": form_updates
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
