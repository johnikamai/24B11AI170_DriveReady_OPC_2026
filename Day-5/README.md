# Day 5 – Memory and Retrieval-Augmented Generation (RAG)

## Project: VoyageMind AI

**Tagline:** Explore Smarter. Travel Better.

## Objective

To enhance the existing AI travel agent with automatic conversation memory, semantic search, retrieval-augmented generation and document-based question answering.

## Technologies Used

- Python
- LangChain
- LangGraph
- Groq API
- GPT-OSS-20B
- ChromaDB
- Sentence Transformers
- FAISS
- PyMuPDF
- NumPy
- Pydantic
- Google Sheets API
- Google Colab
- VS Code

## Concepts Covered

1. Conversation, customer and knowledge memory
2. Thread-based conversation management
3. Automatic checkpointing
4. Text embeddings
5. Vector databases
6. Document chunking
7. Semantic similarity search
8. Retrieval-Augmented Generation
9. Hallucination prevention
10. Agent evaluation and regression testing

## Implementation 1: VoyageMind AI RAG Agent

### Knowledge Base

Created a business knowledge base containing 20 facts covering travel packages, prices, booking requirements, approval procedures and business rules.

Each fact is stored as an individual chunk in ChromaDB.

### Travel Package Catalogue

| Package | Duration | Price per person |
|---|---|---:|
| Goa Explorer | 4 days | ₹12,999 |
| Kerala Escape | 5 days | ₹18,999 |
| Manali Adventure | 6 days | ₹21,999 |
| Jaipur Heritage | 3 days | ₹9,999 |
| Dubai Discovery | 5 days | ₹49,999 |

### Agent Tools

| Tool | Functionality |
|---|---|
| get_price | Calculates accurate package prices and total costs |
| check_availability | Checks simulated seat availability |
| log_booking | Validates and stores pending booking requests |
| search_faq | Retrieves relevant business knowledge |

### Conversation Memory

Implemented InMemorySaver from LangGraph to automatically manage conversation history.

Separate thread IDs maintain independent customer conversations.

Tested multiple conversations using Ravi, Priya and a new customer thread.

### RAG Workflow

Business Knowledge → Chunking → Embeddings → ChromaDB → Semantic Retrieval → LLM → Grounded Response

### Agent Improvements

The initial evaluation identified issues with package recognition, catalogue retrieval and unsupported information.

The following improvements were implemented:

- Package name normalization
- Short destination name recognition
- Hybrid catalogue and semantic retrieval
- Improved tool descriptions
- Stronger anti-hallucination instructions
- Improved booking approval rules
- Regression testing

## Evaluation Results

| Metric | Initial Agent | Improved Agent |
|---|---:|---:|
| Total tests | 18 | 18 |
| Passed | 16 | 18 |
| Failed | 2 | 0 |
| Pass rate | 88.89% | 100% |

**Improvement:** 11.11 percentage points.

**Mentor's sign-off target:** 80%.

**Result:** Target achieved.

These results represent the recorded Colab keyword-based evaluation. They do not guarantee complete factual accuracy or production readiness.

The evaluation agent uses read-only tools to prevent unintended spreadsheet writes.

## Implementation 2: PDF-Based RAG

Developed a separate document question-answering assistant using The Little Lantern PDF.

### Embedding Models Compared

| Model | Dimensions |
|---|---:|
| all-MiniLM-L6-v2 | 384 |
| all-mpnet-base-v2 | 768 |

Used all-MiniLM-L6-v2 for the PDF retrieval implementation.

### PDF Processing

- Extracted PDF text using PyMuPDF.
- Divided the document into 500-character chunks.
- Used a 100-character overlap.
- Generated normalized text embeddings.
- Created a FAISS IndexFlatIP vector index.
- Retrieved relevant chunks using semantic similarity.
- Generated context-grounded answers using Groq.
- Created an interactive PDF question-answering chatbot.
- Tested questions with and without supporting information in the document.

### PDF RAG Workflow

PDF → Text Extraction → Chunking → Embeddings → FAISS → Similarity Search → Retrieved Context → Groq LLM → Answer

## ChromaDB vs FAISS

| Feature | ChromaDB | FAISS |
|---|---|---|
| Type | Vector database | Vector search library |
| Embeddings | Automatic embedding support | Generated separately |
| Document storage | Built-in | Managed separately |
| Application | Business knowledge retrieval | PDF question answering |

## How to Run

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Configure the .env file in the repository root:

```env
GROQ_API_KEY=your_groq_api_key
SPREADSHEET_ID=your_spreadsheet_id
```

Configure the Google Cloud service account and keep credentials.json private in the repository root.

Run the main VoyageMind AI agent:

```bash
python Day-5/task.py
```

Run the PDF RAG assistant:

```bash
python Day-5/PDF_RAG/pdf_rag.py
```

Place The_Little_Lantern.pdf inside the PDF_RAG folder before running the PDF assistant.

Type exit to close the interactive chatbot.

## Security and Limitations

- API keys and Google Cloud credentials are excluded from GitHub.
- Customer information must remain private.
- Conversation memory is temporary and resets when the program restarts.
- Travel packages and seat availability are fictional training data.
- Saved booking requests remain Pending Approval.
- Actual bookings require business-owner verification.
- Production-grade authorization and persistent customer memory require further implementation.
- RAG reduces hallucinations but does not eliminate them entirely.

## Day 6 Preparation

Prepared a business workflow covering:

Customer Request → Intent Identification → Knowledge Retrieval or Booking Validation → Availability Check → Price Calculation → Customer Approval → Save Pending Request → Owner Verification.

This workflow will serve as the foundation for LangGraph workflow development.

## Learning Outcomes

- Understanding different types of AI memory.
- Managing independent customer conversation threads.
- Generating and storing text embeddings.
- Performing semantic similarity searches.
- Building RAG-enabled AI agents.
- Creating PDF question-answering systems.
- Identifying and reducing hallucinations.
- Evaluating and improving agent performance.

## Conclusion

VoyageMind AI has successfully evolved into a single AI agent with business tools, automatic conversation memory, semantic knowledge retrieval and Google Sheets integration.

The improved agent achieved an observed keyword-based evaluation pass rate of 100%, completing the Day 5 single-agent sign-off target and establishing the foundation for Day 6 LangGraph workflows.