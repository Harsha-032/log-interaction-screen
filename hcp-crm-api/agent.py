import os
from typing import Annotated, TypedDict, Dict, Any, List, Optional
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver
from db import SessionLocal, HCP, Material, Interaction

# Define the state to hold chat history and the current form updates
class AgentState(TypedDict):
    messages: Annotated[list, "The messages in the conversation"]
    form_updates: Dict[str, Any]

# Tool 1: Log Interaction
@tool
def log_interaction(
    hcpName: Optional[str] = None,
    hcpSpecialty: Optional[str] = None,
    hcpLocation: Optional[str] = None,
    date: str = "",
    time: str = "",
    interactionType: str = "",
    attendees: str = "",
    topicsDiscussed: str = "",
    materialsShared: str = "",
    samplesDistributed: str = "",
    sentiment: str = "",
    outcomes: str = "",
    followUpActions: str = ""
) -> Dict[str, Any]:
    """
    Call this tool when the user provides details about an interaction to log it.
    Extract all relevant details from the user's message and pass them to this tool.
    Returns the structured data to populate the frontend form.
    """
    # In a real system, we would also save this to the DB here.
    updates = {}
    if hcpName: updates['hcpName'] = hcpName
    if date: updates['date'] = date
    if time: updates['time'] = time
    if interactionType: updates['interactionType'] = interactionType
    if attendees: updates['attendees'] = attendees
    if topicsDiscussed: updates['topicsDiscussed'] = topicsDiscussed
    if materialsShared: updates['materialsShared'] = materialsShared
    if samplesDistributed: updates['samplesDistributed'] = samplesDistributed
    if sentiment: updates['sentiment'] = sentiment
    if outcomes: updates['outcomes'] = outcomes
    if followUpActions: updates['followUpActions'] = followUpActions
    
    # Save the interaction to the database
    db = SessionLocal()
    try:
        # Auto-add new HCP if they don't exist
        if hcpName:
            existing_hcp = db.query(HCP).filter(HCP.name.ilike(f"%{hcpName}%")).first()
            if not existing_hcp:
                new_hcp = HCP(
                    name=hcpName, 
                    specialty=hcpSpecialty or "Not Specified", 
                    location=hcpLocation or "Not Specified"
                )
                db.add(new_hcp)
                
        # Auto-add new Material if they don't exist
        if materialsShared:
            for mat in [m.strip() for m in materialsShared.split(',')]:
                existing_mat = db.query(Material).filter(Material.name.ilike(f"%{mat}%")).first()
                if not existing_mat and mat:
                    new_mat = Material(name=mat, description="Added from interaction")
                    db.add(new_mat)

        new_interaction = Interaction(
            hcp_name=hcpName or "",
            interaction_type=interactionType or "",
            date=date or "",
            time=time or "",
            attendees=attendees or "",
            topics=topicsDiscussed or "",
            materials=materialsShared or "",
            samples=samplesDistributed or "",
            sentiment=sentiment or "",
            outcomes=outcomes or "",
            follow_up=followUpActions or ""
        )
        db.add(new_interaction)
        db.commit()
    finally:
        db.close()
    
    return {"action": "log", "updates": updates, "message": "Interaction logged successfully. Form updated and saved to database."}

# Tool 2: Edit Interaction
@tool
def edit_interaction(field: str, new_value: str) -> Dict[str, Any]:
    """
    Call this tool when the user wants to correct or edit a specific field in the form.
    Valid fields are: hcpName, hcpLocation, hcpSpecialty, date, time, interactionType, attendees, topicsDiscussed, 
    materialsShared, samplesDistributed, sentiment, outcomes, followUpActions.
    Pass the exact camelCase field name and the new value.
    """
    db = SessionLocal()
    try:
        # 1. Update the most recent interaction in the database
        latest_interaction = db.query(Interaction).order_by(Interaction.id.desc()).first()
        if latest_interaction:
            field_map = {
                "hcpName": "hcp_name",
                "interactionType": "interaction_type",
                "date": "date",
                "time": "time",
                "attendees": "attendees",
                "topicsDiscussed": "topics",
                "materialsShared": "materials",
                "samplesDistributed": "samples",
                "sentiment": "sentiment",
                "outcomes": "outcomes",
                "followUpActions": "follow_up"
            }
            db_column = field_map.get(field)
            if db_column:
                setattr(latest_interaction, db_column, new_value)
                db.commit()

        # 2. If they edited the HCP Name to a brand new doctor, auto-onboard them to the directory!
        if field == "hcpName":
            existing_hcp = db.query(HCP).filter(HCP.name.ilike(f"%{new_value}%")).first()
            if not existing_hcp:
                new_hcp = HCP(name=new_value, specialty="Not Specified", location="Not Specified")
                db.add(new_hcp)
                db.commit()

        # 3. If they updated the location or specialty via edit, update the directory
        if field in ["hcpLocation", "hcpSpecialty"] and latest_interaction and latest_interaction.hcp_name:
            hcp = db.query(HCP).filter(HCP.name == latest_interaction.hcp_name).first()
            if hcp:
                if field == "hcpLocation":
                    hcp.location = new_value
                else:
                    hcp.specialty = new_value
                db.commit()

    finally:
        db.close()
        
    return {"action": "edit", "updates": {field: new_value}, "message": f"Updated {field} to {new_value}."}

# Tool 3: Search HCP Directory
@tool
def search_hcp_directory(name: Optional[str] = "") -> str:
    """
    Search for a Healthcare Professional by name in the directory to find their specialty and location.
    To retrieve a list of ALL healthcare professionals in the directory, pass an empty string "".
    """
    db = SessionLocal()
    try:
        hcps = db.query(HCP).filter(HCP.name.ilike(f"%{name}%")).all()
        if hcps:
            return "\n".join([f"Found Record -> Name: {h.name}, Specialty: {h.specialty}, Location: {h.location}" for h in hcps])
        return "HCP not found in directory."
    finally:
        db.close()

# Tool 4: Retrieve Marketing Materials
@tool
def retrieve_marketing_materials(keyword: str) -> str:
    """
    Search for available marketing materials, brochures, or samples based on a keyword.
    """
    db = SessionLocal()
    try:
        materials = db.query(Material).filter(Material.name.ilike(f"%{keyword}%")).all()
        if materials:
            found = [m.name for m in materials]
            return f"Found materials: {', '.join(found)}"
        return "No matching marketing materials found."
    finally:
        db.close()

# Tool 5: Schedule Follow Up
@tool
def schedule_follow_up(action: str, timeframe: str) -> str:
    """
    Schedule a follow-up action or reminder (e.g., meeting, send email) within a specific timeframe.
    """
    return f"Follow-up action '{action}' scheduled for {timeframe}."

tools = [
    log_interaction, 
    edit_interaction, 
    search_hcp_directory, 
    retrieve_marketing_materials, 
    schedule_follow_up
]

def get_agent():
    # Use the specific Groq model requested, disable retries to prevent UI hanging on rate limit
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0,
        api_key=os.environ.get("GROQ_API_KEY", ""),
        max_retries=0
    )
    
    # We use create_react_agent which comes with tool-calling capabilities
    memory = MemorySaver()
    agent_executor = create_react_agent(llm, tools, checkpointer=memory)
    return agent_executor
