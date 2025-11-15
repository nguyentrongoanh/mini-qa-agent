"""
FastAPI server for the Q&A agent.
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
import os
from dotenv import load_dotenv

from .agent import QAAgent
from .llm import LLMClient

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Mini Q&A Agent",
    description="An agentic Q&A system with Wikipedia retrieval",
    version="1.0.0"
)

# Initialize agent (shared instance)
agent = None


class QuestionRequest(BaseModel):
    """Request model for Q&A endpoint."""
    question: str = Field(..., description="The question to answer", min_length=1)
    use_cache: bool = Field(True, description="Whether to use cached Wikipedia results")


class AnswerResponse(BaseModel):
    """Response model for Q&A endpoint."""
    question: str
    answer: str
    used_api: bool
    decision_reasoning: str
    context_retrieved: bool


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str
    provider: str
    model: str


@app.on_event("startup")
async def startup_event():
    """Initialize the agent on startup."""
    global agent
    try:
        llm = LLMClient()
        agent = QAAgent(llm_client=llm)
        print(f"✓ Agent initialized with provider: {llm.provider}, model: {llm.model}")
    except Exception as e:
        print(f"✗ Failed to initialize agent: {e}")
        raise


@app.get("/", response_model=dict)
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Mini Q&A Agent API",
        "version": "1.0.0",
        "endpoints": {
            "POST /ask": "Ask a question",
            "GET /health": "Health check",
            "POST /cache/clear": "Clear context cache"
        }
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")

    return HealthResponse(
        status="healthy",
        provider=agent.llm.provider,
        model=agent.llm.model
    )


@app.post("/ask", response_model=AnswerResponse)
async def ask_question(request: QuestionRequest):
    """
    Ask a question to the Q&A agent.

    The agent will:
    1. Decide if Wikipedia lookup is needed
    2. Retrieve information if needed
    3. Compose an answer
    4. Add source attribution
    """
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")

    try:
        # Clear cache if requested
        if not request.use_cache:
            agent.clear_cache()

        # Get answer from agent
        result = agent.answer(request.question)

        return AnswerResponse(
            question=request.question,
            answer=result["answer"],
            used_api=result["used_api"],
            decision_reasoning=result["decision_reasoning"],
            context_retrieved=result["context_retrieved"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")


@app.post("/cache/clear", response_model=dict)
async def clear_cache():
    """Clear the context cache."""
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")

    agent.clear_cache()
    return {"message": "Cache cleared successfully"}


def run_server(host: str = "0.0.0.0", port: int = 8000, reload: bool = False):
    """
    Run the FastAPI server.

    Args:
        host: Host to bind to
        port: Port to bind to
        reload: Enable auto-reload for development
    """
    import uvicorn
    uvicorn.run(
        "mini_qa_agent.serve:app",
        host=host,
        port=port,
        reload=reload
    )


if __name__ == "__main__":
    run_server(reload=True)
