# UI Test Cases

Copy and paste the following prompts directly into the AI Chat Assistant to extensively test the LangGraph extraction, database querying, and form updating logic.

## 1. Basic Interaction Logging
*Tests basic extraction of entities into the form.*
> "Today I met with Dr. Chen and discussed product X efficiency. The sentiment was positive and I shared the brochures."

## 2. Surgical Form Editing
*Tests the `edit_interaction` tool. Paste this immediately after Test 1 to watch specific fields update without losing the rest of the context.*
> "Actually, I made a mistake. The meeting was in-person with Dr. O'Connor, not Dr. Chen. Also, her sentiment was incredibly positive, not just positive."

## 3. Database Querying (Search HCPs)
*Tests the `search_hcp_directory` tool against the Postgres database.*
> "Can you search the directory for Dr. Martinez and tell me what his specialty is?"

## 4. Database Querying (Search Materials)
*Tests the `retrieve_marketing_materials` tool against the Postgres database.*
> "I have a meeting coming up and I want to share some materials about OncoRoot. Can you search the repository and tell me what PDFs we have available?"

## 5. The Multi-Tool Combo
*Tests the AI's ability to search the database and log an interaction in a single complex thought process.*
> "Can you find what city Dr. Martinez is located in? Also, please log a call with him for today. We discussed the pricing changes, and his sentiment was neutral. Oh, and I distributed those specific CardioPlus samples we have in our repository."

## 6. Auto-Onboarding (Missing Data Handling)
*Tests the agent's ability to realize a doctor doesn't exist in the database, log the interaction anyway, and automatically insert a new row into the `hcps` database table for future reference.*
> "Can you look up Dr. Reynolds in the directory to find his specialty, and then log a meeting with him for today?"

## 7. Complex Context (Attendees, Outcomes, Scheduling)
*Tests extraction of complex, unstructured conversational text.*
> "I just had a call today with Dr. O'Connor. Jane Doe from marketing was also on the line. We discussed the latest clinical trial results for CardioPlus. She seemed neutral about the data, but the key outcome was that she wants to review the full paper. I distributed some CardioPlus Samples. Please schedule a follow up next month."
