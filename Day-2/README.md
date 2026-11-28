# Day 2 – Prompts, Memory and Python for AI Agents

## Project: VoyageMind AI

**Tagline:** Explore Smarter. Travel Better.

## Objective

To develop an interactive AI-powered travel chatbot with conversation memory, few-shot prompting, structured JSON output, reusable Python functions and exception handling.

## Technologies Used

- Python
- Groq API
- GPT-OSS-20B
- OpenAI Python SDK
- Python-dotenv
- Google Colab
- VS Code
- JSON
- Functools

## Concepts Covered

1. Messages and roles
2. System prompt engineering
3. Zero-shot and few-shot prompting
4. Structured JSON output
5. Conversation history and memory
6. Python dictionaries
7. Functions, type hints and docstrings
8. Decorators
9. Exception handling

## Travel Package Catalogue

The following fictional packages are used for training purposes.

| Package | Duration | Price per person |
|---|---|---:|
| Goa Explorer | 4 days | ₹12,999 |
| Kerala Escape | 5 days | ₹18,999 |
| Manali Adventure | 6 days | ₹21,999 |
| Jaipur Heritage | 3 days | ₹9,999 |
| Dubai Discovery | 5 days | ₹49,999 |

## Tasks Implemented

### 1. Business Catalogue

Created Python dictionaries to store package prices and durations.

### 2. System Prompt

Developed a business-specific system prompt containing roles, facts, rules and response format.

### 3. Price Calculation Function

Implemented the get_price() function using type hints, a docstring and input validation.

### 4. Decorator

Implemented the @log_call decorator to record function calls and their results.

### 5. Conversation Memory

Developed an interactive chatbot that maintains conversation history and uses previous messages to understand customer preferences.

### 6. Prompt Rules Experiment

Compared model responses with and without business rules to understand the importance of prompt engineering.

### 7. Few-Shot Classification

Provided three examples to classify customer messages into:

- Booking
- Enquiry
- Complaint

Tested the classifier using five new customer messages.

### 8. JSON Booking Extraction

Implemented structured data extraction using the following fields:

- Customer name
- Travel package
- Number of travellers
- Travel date
- Budget

Used json.loads() to convert the generated JSON into a Python dictionary.

### 9. Memory Trimming

Experimented with memory limits of 8 and 2 recent messages to understand the relationship between conversation history and information retention.

### 10. Exception Handling

Implemented handling for:

- RateLimitError
- APIConnectionError
- JSONDecodeError
- KeyError
- ValueError

## How to Run

Install the dependencies:

```bash
pip install -r requirements.txt
```

Configure the Groq API key in the repository root .env file:

```env
GROQ_API_KEY=your_api_key
```

Run the program from the repository root:

```bash
python Day-2/task.py
```

Enter customer messages into the chatbot and type `exit` to finish the conversation.

## Learning Outcomes

- Designing effective system prompts.
- Maintaining conversation memory.
- Classifying customer messages using few-shot prompting.
- Extracting structured information using JSON.
- Developing reusable business functions.
- Understanding Python decorators.
- Handling application errors gracefully.
- Understanding memory trimming and token efficiency.

## Conclusion

VoyageMind AI has been upgraded from a basic LLM application into an interactive travel chatbot with conversation memory, customer message classification, structured booking extraction and reusable business functions.

This implementation provides the foundation for developing a LangChain-based AI assistant on Day 3.