# Day 8 – VoyageMind AI: Supervised AI Workforce

**Tagline:** Explore Smarter. Travel Better.

## Objective
Build a multi-agent AI workforce with a supervisor that coordinates Marketing, Sales & Support, and Operations agents.

## Technologies Used
- Python
- LangChain
- LangGraph
- Groq LLM
- ChromaDB
- Pydantic
- CSV

## Project Structure
- `tools.py` – Business tools, package information, FAQ search and booking storage.
- `agents.py` – Marketing, Sales & Support, and Operations agents.
- `team.py` – Shared state, supervisor and LangGraph workflow.
- `app.py` – Main application and owner approval interaction.
- `business_facts.txt` – VoyageMind business information.
- `role_cards.txt` – Agent responsibilities and permissions.
- `tests/tests.csv` – Test cases.

## Agent Responsibilities

### 1. Marketing Agent
Creates promotional content and social media drafts. It does not publish content.

### 2. Sales & Support Agent
Handles package enquiries, prices, availability checks and booking preparation.

### 3. Operations Agent
Saves approved booking requests and generates demo invoices.

### 4. Supervisor
Routes tasks to the appropriate agent and coordinates the workflow.

### 5. Human Owner
Reviews booking requests and approves or rejects them before saving.

## Important Business Rules
- Package availability is simulated.
- Booking requests require human owner approval.
- Rejected bookings are not saved.
- Invoices are demonstration outputs, not payment receipts.
- No real travel reservation or payment is processed.

## Testing
Tested:
- Package price enquiry.
- Owner-approved booking.
- Owner-rejected booking.
- Marketing content generation.
- Supervisor routing and workflow logging.
- Recursion-limit experiment.

## Run the Application

Activate the project's virtual environment and install dependencies:

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r Day-8/requirements.txt
python Day-8/app.py
```

## Learning Outcomes
- Multi-agent architecture.
- Supervisor-based routing.
- Shared state using TypedDict.
- LangGraph conditional edges.
- Human-in-the-loop approval.
- Agent handoffs and recursion limits.
- Logging and workflow testing.