# Day 1 – LLM Fundamentals and First API Call

## Project: VoyageMind AI

**Tagline:** Explore Smarter. Travel Better.

## Objective

To understand Large Language Models (LLMs), API integration, temperature, tokens, hallucinations and conversation memory by developing a basic AI-powered travel assistant.

## Technologies Used

- Python
- Groq API
- GPT-OSS-20B
- OpenAI Python SDK
- Google Colab
- VS Code
- Python-dotenv

## Tasks Implemented

1. Established a connection to the Groq API.
2. Executed the first LLM API call.
3. Compared temperature values of 0.2 and 1.2.
4. Created a business system prompt with five facts and three rules.
5. Tested responses with and without business facts.
6. Demonstrated conversation memory.
7. Compared English and Telugu token usage.
8. Tested three customer enquiries.
9. Prepared ten frequently asked customer questions.

## Travel Packages

The following are fictional packages created for this training project.

| Package | Duration | Price per person |
|---|---|---|
| Goa Explorer | 4 days | ₹12,999 |
| Kerala Escape | 5 days | ₹18,999 |
| Manali Adventure | 6 days | ₹21,999 |
| Jaipur Heritage | 3 days | ₹9,999 |
| Dubai Discovery | 5 days | ₹49,999 |

## Experimental Results

### Temperature

Low temperature generated relatively focused taglines, while higher temperature produced more varied responses.

### Hallucination

Without business facts, the model could not provide the exact Goa package price. After providing business facts, it correctly returned ₹12,999.

### Memory

Without conversation history, the model could not remember the customer's name or destination. With conversation history, it correctly remembered Ravi and Goa.

### Token Comparison

| Language | Input Tokens | Output Tokens | Total Tokens |
|---|---:|---:|---:|
| English | 250 | 115 | 365 |
| Telugu | 253 | 99 | 352 |

### Customer Enquiries

- Kerala Escape price: ₹18,999 for 5 days.
- Package below ₹10,000: Jaipur Heritage.
- Dubai booking: Refused confirmation without verification.

## How to Run

Install the required dependencies:

```bash
pip install openai python-dotenv
```

Create a `.env` file in the repository root and configure your Groq API key:

```env
GROQ_API_KEY=your_api_key
```

Run the program from the repository root:

```bash
python Day-1/task.py
```

## Learning Outcomes

- Understanding LLM fundamentals.
- Integrating an LLM using an API.
- Designing business-specific system prompts.
- Understanding temperature and token usage.
- Reducing hallucinations using business context.
- Understanding conversation history and memory.
- Managing API credentials securely.

## Conclusion

Successfully developed and executed the first version of VoyageMind AI, a basic travel assistant capable of answering customer enquiries using predefined business information.