# Day 6 – Workflows, Planning and LangGraph

## Project: VoyageMind AI

**Tagline:** Explore Smarter. Travel Better.

## Objective

Transform the existing single-agent travel assistant into a structured multi-agent workflow using LangGraph and conditional routing.

## Technologies Used

- Python
- LangChain
- LangGraph
- Groq API
- GPT-OSS-20B
- Pydantic
- ChromaDB
- Google Colab
- VS Code

## Concepts Covered

- Workflows versus agents
- Chain-of-Thought
- ReAct
- Plan-and-Execute
- Plain Python routing
- Structured intent classification
- LangGraph state
- Nodes and edges
- Conditional edges
- Graph compilation
- Graph visualization
- Streaming execution
- Multi-agent workflows

## Intent Classification

The classifier uses Pydantic, Literal and structured JSON output to classify customer messages into three categories.

| Intent | Responsibility |
|---|---|
| faq | Travel enquiries, prices and policies |
| booking | Travel booking preparation |
| other | Greetings and unrelated messages |

## Specialized Agents

### FAQ Agent

Tools:

- get_price
- check_availability
- search_faq

### Booking Agent

Tools:

- get_price
- check_availability

The booking agent prepares draft requests without executing actual bookings.

## LangGraph State

The TravelState TypedDict contains:

- message
- intent
- reply

## Workflow Architecture

START → Classifier → Conditional Routing → FAQ Agent / Booking Agent / Other Handler → END

The workflow contains four registered nodes and three routing branches.

## Evaluation Results

| Metric | Initial Result |
|---|---:|
| Total tests | 15 |
| Passed | 14 |
| Failed | 1 |
| Routing accuracy | 93.33% |
| FAQ branch executions | 5 |
| Booking branch executions | 6 |
| Other branch executions | 4 |

The initial evaluation identified one misclassified booking-policy question.

The classifier was improved using additional instructions and few-shot examples, followed by regression testing.

Final regression accuracy: INSERT_CELL_48_RESULT

Routing accuracy measures correct classification and branch execution, not complete factual accuracy.

## Additional Features

- Package name normalization
- Retrieval-Augmented Generation
- Telugu-English intent classification
- Ambiguous customer message testing
- Interactive travel chatbot
- Streaming workflow execution

## Day 7 Preparation

Created owner_approval.txt containing proposed human-in-the-loop requirements for booking confirmation, payments, cancellations, refunds and other sensitive business operations.

## How to Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure GROQ_API_KEY in the private root .env file.

Execute:

```bash
python Day-6/task.py
```

Type exit to terminate the interactive chatbot.

## Limitations

- Graph-level conversation memory is not implemented yet.
- Seat availability is simulated.
- The workflow does not execute actual bookings or spreadsheet writes.
- Human approval enforcement is planned for Day 7.

## Conclusion

Implemented a LangGraph-based multi-agent workflow for VoyageMind AI with structured intent classification, specialized agents, conditional routing, visualization and automated evaluation. This establishes the foundation for human-in-the-loop workflows.