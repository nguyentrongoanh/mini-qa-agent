# Mini Q&A Agent

An agentic Q&A system implementing a decision-based retrieval loop with Wikipedia integration.

## Overview

This project demonstrates a minimal but functional agentic loop:

```
User Query → Controller (LLM 'Decider') → [Wikipedia API] → Context Cache → Answer Composer (LLM) → Response
```

### How It Works

1. **Decide**: The controller LLM determines if the question requires external information
2. **Retrieve**: If needed, fetches relevant data from Wikipedia API
3. **Compose**: An LLM generates an answer using the retrieved context (or general knowledge)
4. **Attribute**: Sources are cited in the final response

## Features

- **Provider-agnostic LLM wrapper**: Works with OpenAI or Anthropic
- **Intelligent decision-making**: Only retrieves when necessary
- **In-memory caching**: Avoids redundant API calls
- **Multiple interfaces**:
  - FastAPI server
  - Command-line interface (interactive and single-shot)
  - Python library

## Requirements

- Python 3.10+
- An API key for either:
  - OpenAI (set `OPENAI_API_KEY`)
  - Anthropic (set `ANTHROPIC_API_KEY`)

## Installation

1. **Clone or download this project**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   ```bash
   # Copy the example file
   cp mini_qa_agent/.env.example mini_qa_agent/.env

   # Edit .env and add your API key
   # Either OPENAI_API_KEY or ANTHROPIC_API_KEY
   ```

## Usage

### Option 1: Command Line Interface (CLI)

#### Interactive Mode
```bash
python -m mini_qa_agent.cli
```

Then ask questions interactively:
```
❓ Your question: What is the capital of France?
❓ Your question: Who wrote Hamlet?
```

Type `quit`, `exit`, or `q` to exit.

#### Single Question Mode
```bash
python -m mini_qa_agent.cli -q "What is quantum computing?"
```

#### Verbose Mode (shows decision-making details)
```bash
python -m mini_qa_agent.cli -v -q "Who discovered penicillin?"
```

#### Specify Provider
```bash
python -m mini_qa_agent.cli --provider openai -q "What is machine learning?"
python -m mini_qa_agent.cli --provider anthropic -q "Explain photosynthesis"
```

### Option 2: FastAPI Server

1. **Start the server**:
   ```bash
   python -m mini_qa_agent.serve
   ```

   Or with uvicorn directly:
   ```bash
   uvicorn mini_qa_agent.serve:app --reload
   ```

2. **Access the API**:
   - Interactive docs: http://localhost:8000/docs
   - API root: http://localhost:8000/

3. **Make requests**:
   ```bash
   curl -X POST "http://localhost:8000/ask" \
     -H "Content-Type: application/json" \
     -d '{"question": "What is the Eiffel Tower?"}'
   ```

### Option 3: Python Library

```python
from mini_qa_agent import QAAgent

# Initialize agent (auto-detects provider from env)
agent = QAAgent()

# Ask a question
result = agent.answer("What is the capital of France?")

print(result['answer'])
print(f"Used Wikipedia: {result['used_api']}")
```

## Project Structure

```
mini_qa_agent/
├── .env.example          # Environment variables template
├── __init__.py           # Package initialization
├── agent.py              # Core logic (decide → retrieve → compose → attribute)
├── tools.py              # API client(s) e.g., Wikipedia
├── llm.py                # Provider-agnostic LLM wrapper
├── serve.py              # FastAPI server
└── cli.py                # Command-line runner

requirements.txt          # Python dependencies
README.md                 # This file
```

## API Endpoints

### POST /ask
Ask a question to the agent.

**Request**:
```json
{
  "question": "What is the capital of France?",
  "use_cache": true
}
```

**Response**:
```json
{
  "question": "What is the capital of France?",
  "answer": "The capital of France is Paris.\n\n---\nSource: Wikipedia",
  "used_api": true,
  "decision_reasoning": "Requires factual lookup",
  "context_retrieved": true
}
```

### GET /health
Check API health and configuration.

### POST /cache/clear
Clear the context cache.

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENAI_API_KEY` | OpenAI API key | One of these |
| `ANTHROPIC_API_KEY` | Anthropic API key | One of these |

## Security Note

**Always load API keys from environment variables, never hard-code them.**

This project follows this best practice by using `python-dotenv` to load keys from a `.env` file (which should never be committed to version control).

## Examples

### Example 1: Question requiring Wikipedia
```
❓ Your question: Who was the first person on the moon?

Answer:
The first person on the moon was Neil Armstrong. He stepped onto the lunar
surface on July 20, 1969, during NASA's Apollo 11 mission.

---
Source: Wikipedia
```

### Example 2: Question not requiring Wikipedia
```
❓ Your question: What is 2 + 2?

Answer:
2 + 2 equals 4.
```

## Extending the Agent

### Add New Tools

Edit [tools.py](mini_qa_agent/tools.py) to add new API clients:

```python
class NewsClient:
    def search(self, query: str):
        # Implementation
        pass
```

### Add New Providers

Edit [llm.py](mini_qa_agent/llm.py) to support additional LLM providers:

```python
elif self.provider == "cohere":
    # Implementation
    pass
```

### Customize Decision Logic

Edit the `decide()` method in [agent.py](mini_qa_agent/agent.py) to change how the agent decides when to retrieve information.

## Troubleshooting

### ImportError: No module named 'openai' or 'anthropic'
```bash
pip install openai anthropic
```

### ValueError: No API key found
Make sure you've set either `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` in your environment or `.env` file.

### Wikipedia API timeout
The default timeout is 10 seconds. You can adjust it in [tools.py](mini_qa_agent/tools.py):
```python
client = WikipediaClient(timeout=20.0)
```

## License

This is a demonstration project for educational purposes.

## Contributing

Feel free to open issues or submit pull requests with improvements!
