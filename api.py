#!/usr/bin/env python
"""
FastAPI Backend for Mental Health RAG Chatbot
==============================================

Production API using the modular RAG pipeline.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import sys
import requests
from pathlib import Path

# Ensure src is in path
sys.path.insert(0, str(Path(__file__).parent))

from src.pipeline import ProductionRAGPipeline
from src.config import Config
from src.prompt_builder import ConversationMessage

# Initialize FastAPI app
app = FastAPI(
    title="Mental Health RAG API",
    description="Production API for mental health support chatbot with RAG",
    version="2.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # Vite and common React ports
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize pipeline (lazy loading)
pipeline_instance = None

def get_pipeline():
    """Get or create pipeline instance."""
    global pipeline_instance
    if pipeline_instance is None:
        try:
            config = Config()
            pipeline_instance = ProductionRAGPipeline(config, enable_logging=True)
            
            # Primary: Load from PubMed API (real data)
            try:
                print("Fetching knowledge base from PubMed API...")
                num_indexed = pipeline_instance.ingest_and_index("api", source_type="api")
                print(f"✓ Knowledge base loaded from PubMed API ({num_indexed} chunks)")
            except Exception as api_err:
                print(f"⚠ API fetch failed ({api_err}), falling back to JSON...")
                # Fallback: Load from local JSON
                kb_path = Path("data/knowledge_base.json")
                if kb_path.exists():
                    pipeline_instance.ingest_and_index(str(kb_path))
                    print("✓ Knowledge base loaded from JSON fallback")
                else:
                    print("⚠ No knowledge base available")
            
            print("✓ Pipeline initialized successfully")
        except Exception as e:
            print(f"✗ Error initializing pipeline: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to initialize pipeline: {str(e)}")
    return pipeline_instance


class Message(BaseModel):
    """Conversation message."""
    role: str  # 'user' or 'assistant'
    content: str


class ChatRequest(BaseModel):
    """Request model for chat endpoint."""
    message: str
    conversation_history: Optional[List[Message]] = None


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""
    response: str
    is_crisis: bool = False
    retrieval_count: int = 0
    metadata: dict = {}


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "online",
        "service": "Mental Health RAG API",
        "version": "1.0.0"
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Chat endpoint that processes user messages through the RAG pipeline.
    
    Args:
        request: ChatRequest with user message and optional conversation history
        
    Returns:
        ChatResponse with AI response, crisis flag, and metadata
    """
    if not request.message or not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    try:
        pipeline = get_pipeline()
        
        # Convert conversation history if provided
        history = None
        if request.conversation_history:
            history = [
                ConversationMessage(role=msg.role, content=msg.content)
                for msg in request.conversation_history
            ]
        
        # Process through pipeline
        response, metadata = pipeline.query(
            request.message,
            conversation_history=history
        )
        
        return ChatResponse(
            response=response,
            is_crisis=metadata.get('crisis_detected', False),
            retrieval_count=metadata.get('retrieval_count', 0),
            metadata=metadata
        )
    except Exception as e:
        print(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"Chat processing failed: {str(e)}")


@app.get("/health")
async def health():
    """Detailed health check with component status."""
    try:
        config = Config()
        
        health_status = {
            "status": "healthy",
            "pipeline_initialized": pipeline_instance is not None,
            "api_key_configured": bool(config.gemini_api_key)
        }
        
        # Get component health if pipeline initialized
        if pipeline_instance:
            component_health = pipeline_instance.health_check()
            health_status["components"] = component_health
            
            stats = pipeline_instance.get_stats()
            health_status["knowledge_base_docs"] = stats["knowledge_base"]["document_count"]
        
        return health_status
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }


@app.get("/stats")
async def stats():
    """Get pipeline statistics."""
    try:
        pipeline = get_pipeline()
        return pipeline.get_stats()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get stats: {str(e)}")


@app.get("/quotes")
async def get_quotes():
    """Proxy endpoint for ZenQuotes API — returns 50 inspirational quotes."""
    try:
        resp = requests.get("https://zenquotes.io/api/quotes", timeout=5)
        resp.raise_for_status()
        data = resp.json()
        # Filter placeholder quotes
        return [q for q in data if q.get("a") != "zenquotes.io"]
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Failed to fetch quotes: {str(e)}")


@app.get("/quotes/today")
async def get_quote_of_the_day():
    """Proxy endpoint for ZenQuotes Quote of the Day."""
    try:
        resp = requests.get("https://zenquotes.io/api/today", timeout=5)
        resp.raise_for_status()
        data = resp.json()
        if data and data[0].get("a") != "zenquotes.io":
            return data[0]
        return {"q": "Every day is a new beginning.", "a": "Unknown"}
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Failed to fetch quote: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Mental Health RAG API Server...")
    print("📍 Server will be available at: http://localhost:8000")
    print("📖 API docs available at: http://localhost:8000/docs")
    print("\nPress CTRL+C to stop the server\n")
    
    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
