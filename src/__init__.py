# src package initialization
"""
Mental Health RAG System
========================

Production-grade Retrieval-Augmented Generation system for mental health support.
Built with Google Gemini, SentenceTransformers, and ChromaDB.

Modules:
    - config: Environment and API configuration
    - ingestion: Data fetching and cleaning
    - chunking: Semantic text chunking
    - embeddings: Text embedding utilities
    - vector_store: ChromaDB document storage
    - retriever: Advanced semantic retrieval
    - prompt_builder: Prompt engineering for Gemini
    - llm_gemini: Gemini LLM with retry logic
    - safety: Crisis detection and safe response handling
    - pipeline: Production RAG pipeline orchestrator

IMPORTANT DISCLAIMERS:
    - This system is NOT a replacement for professional mental health care
    - It provides supportive information only, not medical advice
    - Users in crisis are directed to emergency resources
"""

from .config import Config
from .embeddings import EmbeddingModel
from .vector_store import VectorStore
from .safety import SafetyChecker
from .pipeline import ProductionRAGPipeline
from .ingestion import MentalHealthDataIngestion
from .chunking import TextChunker
from .retriever import Retriever
from .prompt_builder import PromptBuilder
from .llm_gemini import GeminiLLM

__version__ = "2.0.0"
__all__ = [
    "Config",
    "EmbeddingModel", 
    "VectorStore",
    "SafetyChecker",
    "ProductionRAGPipeline",
    "MentalHealthDataIngestion",
    "TextChunker",
    "Retriever",
    "PromptBuilder",
    "GeminiLLM"
]
