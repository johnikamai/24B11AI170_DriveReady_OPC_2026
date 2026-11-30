# Day 7 – VS Code, Hand-offs and Owner Approval

## Project: VoyageMind AI

**Tagline:** Explore Smarter. Travel Better.

## Objective

Implement a structured multi-agent workflow with Human-in-the-Loop approval using LangGraph in VS Code.

## Technologies Used

- Python
- LangChain
- LangGraph
- Groq API
- GPT-OSS-20B
- Pydantic
- Python-dotenv
- CSV
- VS Code
- Git and GitHub

## Concepts Covered

- Virtual environments
- Environment variables and secret management
- Separation of agent responsibilities
- Structured hand-offs
- Pydantic validation
- Shared workflow state
- Checkpointing
- Human-in-the-Loop
- Interrupt and resume
- Conditional routing
- Approval-controlled data storage

## Project Structure

```text
Day-7/
├── tools.py
├── graph.py
├── app.py
├── experiment.py
├── agent_roles.txt
├── requirements.txt
├── README.md
├── data/
│   ├── bookings.csv
│   └── experiment.csv
└── tests/
    └── tests.csv
```

Generated booking CSV files are excluded from GitHub for privacy.

## Agent Responsibilities

### Sales & Support

Extracts customer booking details, validates inputs, checks simulated availability and calculates the total package price.

### Operations

Receives validated booking information and saves records only after owner approval.

## Structured Hand-off

The booking model contains:

- Customer name
- Travel package
- Number of travellers
- Travel date

The validated draft also contains the calculated total cost.

## LangGraph Workflow

START → Sales → Owner Approval → Operations or Decline → END

### Nodes

| Node | Responsibility |
|---|---|
| sales | Prepare and validate booking |
| owner_approval | Pause and obtain human approval |
| operations | Save approved booking |
| decline | Reject booking without saving |

## Human-in-the-Loop

The workflow uses:

- InMemorySaver
- Unique thread IDs
- interrupt()
- Command(resume=...)

The graph pauses before saving a booking and resumes only after receiving an owner decision.

## Testing

The following scenarios were included in the testing procedure:

1. Owner approval
2. Owner rejection
3. Invalid package
4. Missing travel date
5. Invalid traveller count
6. Insufficient simulated availability
7. Past travel date

## Duplicate-Saving Experiment

A separate experiment demonstrates the danger of performing a file write before interrupt().

Expected behaviour:

- Initial records: 0
- Records before approval: 1
- Records after resume: 2

The correct implementation prevents this issue by placing the saving operation in a separate node after approval.

## How to Run

Activate the virtual environment and install dependencies.

```bash
pip install -r Day-7/requirements.txt
```

Configure GROQ_API_KEY in the private root .env file.

Run the main application:

```bash
python Day-7/app.py
```

Run the isolated duplicate-saving experiment:

```bash
python Day-7/experiment.py
```

## Security

- API keys are stored in .env.
- Secret files and virtual environments are excluded from Git.
- Generated customer booking records are excluded from Git.
- Sales & Support cannot directly save bookings.
- Owner approval is enforced through graph routing.

## Limitations

- Seat availability is simulated.
- Checkpoints are stored in memory.
- Owner identity authentication is not implemented.
- Actual flight, hotel and travel reservations are not performed.
- Production-grade duplicate prevention and persistent checkpointing are not implemented.

## Day 8 Preparation

Defined responsibilities for Marketing, Sales & Support and Operations agents to support the upcoming supervisor-based architecture.

## Conclusion

Implemented a Human-in-the-Loop booking workflow using LangGraph, structured hand-offs, checkpoints and conditional approval. The system separates booking preparation from approved record execution and provides a foundation for a supervised multi-agent architecture.