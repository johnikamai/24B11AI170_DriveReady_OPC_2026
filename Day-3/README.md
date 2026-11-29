# Day 3 – Your First AI Agent and LangChain

## Project: VoyageMind AI

**Tagline:** Explore Smarter. Travel Better.

## Objective

To understand AI agents, implement a LangChain-based travel assistant with conversation memory, evaluate its responses using automated testing and prepare business functions for tool integration.

## Technologies Used

- Python
- LangChain
- LangChain-Groq
- Groq API
- GPT-OSS-20B
- Python-dotenv
- CSV
- Google Colab
- VS Code

## Concepts Covered

1. Chatbot vs AI agent
2. Four components of an AI agent
3. Agent loop
4. Three levels of AI
5. Agent selection
6. LangChain framework
7. Models, prompt templates and chains
8. Automated AI evaluation

## Travel Package Catalogue

| Package | Duration | Price per person |
|---|---|---:|
| Goa Explorer | 4 days | ₹12,999 |
| Kerala Escape | 5 days | ₹18,999 |
| Manali Adventure | 6 days | ₹21,999 |
| Jaipur Heritage | 3 days | ₹9,999 |
| Dubai Discovery | 5 days | ₹49,999 |

All package prices and availability values are fictional and used for educational purposes.

## Tasks Implemented

### 1. LangChain Integration

Connected the GPT-OSS-20B model using ChatGroq and the Groq API.

### 2. Prompt Template and Chain

Implemented a reusable LangChain pipeline using:

- ChatPromptTemplate
- MessagesPlaceholder
- ChatGroq
- StrOutputParser

### 3. Conversation Memory

Implemented conversation history to remember customer names, destinations and travel preferences.

### 4. Automated Testing

Created tests.csv containing ten customer questions and expected keywords.

Implemented a testing function to evaluate responses and calculate the pass rate.

### 5. Prompt Improvement

Improved the system prompt with additional instructions to prevent unsupported claims about hotel inclusions, flights, cancellation policies and booking confirmations.

### 6. Temperature Experiment

Compared model responses at temperatures 0.3 and 1.0 to study response consistency.

## Test Results

| Experiment | Temperature | Pass Rate |
|---|---:|---|
| Original prompt | 0.3 | Enter actual result |
| Improved prompt | 0.3 | Enter actual result |
| High temperature – Run 1 | 1.0 | Enter actual result |
| High temperature – Run 2 | 1.0 | Enter actual result |

Keyword-based testing provides a basic evaluation of model responses but does not guarantee complete factual correctness.

### 7. LangChain Agent

Created an agent using create_agent() with a business-specific system prompt.

The agent currently has an empty tool list. Actual tools will be integrated on Day 4.

### 8. Business Functions

Implemented two Python functions with type hints and docstrings:

- get_price(): Calculates total travel package cost.
- check_availability(): Checks simulated seat availability.

### 9. Agent or Not

| Business Task | Suitable Approach |
|---|---|
| Calculate total package cost | Plain Python code |
| Generate travel advertisements | One LLM call |
| Check availability, calculate cost and save booking requests | AI agent |

## How to Run

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Configure the Groq API key in the repository root .env file:

```env
GROQ_API_KEY=your_api_key
```

Execute the Python program from the repository root:

```bash
python Day-3/task.py
```

## Learning Outcomes

- Understanding the architecture of AI agents.
- Developing applications using LangChain.
- Implementing reusable prompt templates.
- Maintaining conversation memory.
- Evaluating AI responses through automated tests.
- Improving prompts through regression testing.
- Understanding the effect of temperature.
- Preparing Python functions for agent tool integration.

## Conclusion

VoyageMind AI has been successfully extended into a LangChain-based travel assistant with conversation memory, automated testing and an initial agent architecture.

The business functions developed in Day 3 provide the foundation for tool integration on Day 4.