# Quick Start Guide

## 1. Install Dependencies

```bash
pip install fastapi uvicorn httpx pydantic python-dotenv openai anthropic
```

## 2. Set Up API Key

Create a `.env` file in the `mini_qa_agent/` directory:

```bash
# For OpenAI
OPENAI_API_KEY=sk-your-key-here

# OR for Anthropic
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

## 3. Run the Agent

### Option A: CLI (Interactive)
```bash
python -m mini_qa_agent.cli
```

### Option B: CLI (Single Question)
```bash
python -m mini_qa_agent.cli -q "What is the capital of France?"
```

### Option C: FastAPI Server
```bash
python -m mini_qa_agent.serve
# Then visit http://localhost:8000/docs
```

### Option D: Python Code
```python
from mini_qa_agent import QAAgent

agent = QAAgent()
result = agent.answer("Who invented the telephone?")
print(result['answer'])
```

## How It Works

```
┌─────────────┐
│ User Query  │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────┐
│  Controller (LLM Decider)   │
│  needs_api = True/False     │
└──────┬──────────────────────┘
       │
       ├──────── True ──────▶ ┌──────────────┐
       │                      │ Wikipedia API │
       │                      └──────┬────────┘
       │                             │
       │                             ▼
       │                      ┌──────────────┐
       │                      │Context Cache │
       │                      │ (in-memory)  │
       │                      └──────┬────────┘
       │                             │
       └──────── False ──────────────┤
                                     │
                                     ▼
                              ┌──────────────┐
                              │Answer        │
                              │Composer (LLM)│
                              └──────┬────────┘
                                     │
                                     ▼
                              ┌──────────────┐
                              │ Attributed   │
                              │ Response     │
                              └──────────────┘
```

## Test It Out

Try these example questions:

**Questions that require Wikipedia:**
- "Who was the first person on the moon?"
- "What is the capital of Japan?"
- "When was the Eiffel Tower built?"

**Questions that don't require Wikipedia:**
- "What is 5 + 5?"
- "What are the primary colors?"
- "How do you say hello in Spanish?"

The agent will automatically decide which questions need external lookup!
