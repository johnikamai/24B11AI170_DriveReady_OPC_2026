# Day 4 – Tools, Structured Output and Google Sheets

## Project: VoyageMind AI

**Tagline:** Explore Smarter. Travel Better.

## Objective

To develop a tool-enabled AI travel agent capable of calculating package prices, checking simulated availability, validating customer information and storing booking requests in Google Sheets.

## Technologies Used

- Python
- LangChain
- LangChain-Groq
- Groq API
- GPT-OSS-20B
- Pydantic
- Google Sheets API
- Google Drive API
- Gspread
- Google Cloud Service Account
- Python-dotenv
- Google Colab
- VS Code

## Concepts Covered

1. Importance of tools in AI agents
2. Function calling
3. Tool decorators and docstrings
4. Agent creation with tools
5. Rate limits and exception handling
6. Structured output using Pydantic
7. Google Sheets integration
8. Agent trace analysis

## Travel Package Catalogue

| Package | Duration | Price per person | Simulated seats |
|---|---|---:|---:|
| Goa Explorer | 4 days | ₹12,999 | 10 |
| Kerala Escape | 5 days | ₹18,999 | 8 |
| Manali Adventure | 6 days | ₹21,999 | 5 |
| Jaipur Heritage | 3 days | ₹9,999 | 12 |
| Dubai Discovery | 5 days | ₹49,999 | 4 |

All prices and availability information are fictional and intended for educational purposes.

## Tasks Implemented

### 1. Tool Integration

Converted Python functions into LangChain tools using the @tool decorator.

| Tool | Functionality |
|---|---|
| get_price | Calculates package prices and total travel costs |
| check_availability | Checks simulated seat availability |
| log_booking | Validates and saves pending booking requests |

### 2. Pydantic Data Validation

Created a Booking model containing:

- Customer name
- Travel package
- Number of travellers
- Travel date

Implemented validation for unknown packages, invalid traveller counts and incorrect date formats.

### 3. Structured Output

Used with_structured_output() to extract booking information from five unstructured customer messages and convert it into validated Pydantic objects.

### 4. Google Sheets Integration

Created the VoyageMind AI Bookings spreadsheet to store booking requests.

The spreadsheet contains the following fields:

| Field | Description |
|---|---|
| name | Customer name |
| package | Selected travel package |
| travellers | Number of travellers |
| travel_date | Requested travel date |
| total | Total package cost |
| status | Pending Approval |

### 5. Agent with Tools

Created a LangChain agent using create_agent() and registered three business tools.

The agent can select appropriate tools according to customer requests.

### 6. Conversation Memory

Maintained conversation history, including customer messages, AI responses, tool calls and tool results.

### 7. Agent Trace Analysis

Used pretty_print() to inspect agent execution and count model and tool calls.

### 8. Tool Naming Experiment

Compared a descriptive get_price tool with a poorly described tool named tool1 to understand the importance of meaningful tool names and docstrings.

### 9. Invalid Booking Tests

Tested the following situations:

- Unknown travel package
- Missing travel date
- Zero travellers

Checked spreadsheet record counts to detect unintended booking entries.

### 10. Automated Test Cases

Extended the Day 3 test dataset from 10 to 13 customer questions.

### 11. Business Knowledge Base

Created business_facts.txt containing 20 business facts for Retrieval-Augmented Generation (RAG) on Day 5.

### 12. Local Authentication

Configured a Google Cloud service account to securely access the existing Google Sheet from VS Code.

## Project Workflow

Customer Request → AI Agent → Tool Selection → Python Function Execution → Data Validation → Google Sheets → Final Response

## Security and Business Rules

- API keys and credentials are excluded from GitHub.
- Google Sheets access is restricted.
- Booking requests must contain valid customer information.
- Package prices are calculated using Python tools.
- Customer approval is requested before saving.
- New booking requests have Pending Approval status.
- Actual bookings require business-owner verification.
- Simulated availability does not represent real travel inventory.

The current approval mechanism is a demonstration based on prompt instructions and is not a production-grade authorization system.

## How to Run

Install the dependencies:

```bash
pip install -r requirements.txt
```

Create a .env file in the repository root:

```env
GROQ_API_KEY=your_groq_api_key
SPREADSHEET_ID=your_spreadsheet_id
```

Configure your Google Cloud service account and securely store its private credentials.json file in the repository root.

Enable the Google Sheets API and Google Drive API, and provide the service account with access to the spreadsheet.

Execute:

```bash
python Day-4/task.py
```

Enter no when asked to save another demonstration booking if you want to avoid duplicate records.

## Learning Outcomes

- Converting Python functions into AI tools.
- Understanding automatic function calling.
- Developing tool-enabled LangChain agents.
- Validating structured data with Pydantic.
- Integrating AI agents with Google Sheets.
- Understanding agent execution traces.
- Handling invalid customer requests.
- Configuring secure local authentication.
- Preparing business knowledge for RAG.

## Conclusion

VoyageMind AI has evolved from a conversational chatbot into a tool-enabled travel assistant capable of performing calculations, checking simulated availability, validating booking information and storing pending booking requests in Google Sheets.

The business knowledge base created today provides the foundation for Day 5 RAG implementation.