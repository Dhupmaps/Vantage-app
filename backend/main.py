import os
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langchain_core.messages import HumanMessage
from .graph import build_graph

_DOTENV_PATH = Path(__file__).with_name(".env")
# Always try to load backend/.env regardless of working directory.
load_dotenv(dotenv_path=_DOTENV_PATH, override=False)

app = FastAPI(title="Vantage API", description="AI-Powered Business Management System")

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development to handle dynamic ports (e.g. 5174, 5175)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_graph = None


def get_graph():
    """Lazy graph init so the server can boot even before env vars are set."""
    global _graph
    if _graph is None:
        _graph = build_graph()
    return _graph

class QueryRequest(BaseModel):
    message: str

class QueryResponse(BaseModel):
    response: str
    messages: list = []

@app.get("/health")
def health():
    return {
        "ok": True,
        "openai_configured": bool(os.getenv("OPENAI_API_KEY")),
        "db_configured": all([
            os.getenv("DB_USER"),
            os.getenv("DB_PASS"),
            os.getenv("DB_HOST"),
            os.getenv("DB_NAME")
        ])
    }

@app.post("/query", response_model=QueryResponse)
def query(req: QueryRequest):
    try:
        if not os.getenv("OPENAI_API_KEY"):
            raise HTTPException(
                status_code=400,
                detail=f"OPENAI_API_KEY is not set. Ensure {_DOTENV_PATH} exists and contains OPENAI_API_KEY.",
            )

        # Initialize state with user message
        initial_state = {
            "messages": [HumanMessage(content=req.message)],
            "next": ""
        }
        
        # Run the graph (will use SQLite fallback if MySQL fails)
        # SAFEGUARD: Limit recursion to prevent infinite loops (cost protection)
        result = get_graph().invoke(initial_state, config={"recursion_limit": 25})
        
        # Extract the final response from messages
        final_messages = result.get("messages", [])
        response_text = ""
        
        # Get the last AI message as the response
        for msg in reversed(final_messages):
            if hasattr(msg, "content") and hasattr(msg, "name"):
                if msg.name in ["Sales_Analyst", "Inventory_Manager", "HR_Director", "Forecast_Analyst"]:
                    response_text = msg.content
                    break
        
        if not response_text:
            # Fallback: get any AI message content
            for msg in reversed(final_messages):
                if hasattr(msg, "content") and isinstance(msg.content, str):
                    response_text = msg.content
                    break
        
        return QueryResponse(response=response_text or "No response generated", messages=[])
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@app.get("/")
def root():
    return {"message": "Vantage API is running", "docs": "/docs"}
