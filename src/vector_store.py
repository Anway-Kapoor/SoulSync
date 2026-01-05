"""
Vector Store Module
===================

ChromaDB integration for document storage and semantic retrieval.
Handles all vector database operations for the RAG system.

Usage:
    from src.vector_store import VectorStore
    from src.embeddings import EmbeddingModel
    
    embedder = EmbeddingModel()
    store = VectorStore(embedder, collection_name="mental_health_docs")
    
    # Add documents
    store.add_documents(
        documents=["doc1 text", "doc2 text"],
        metadatas=[{"source": "guide1"}, {"source": "guide2"}],
        ids=["doc1", "doc2"]
    )
    
    # Retrieve relevant context
    results = store.retrieve("anxiety management tips", top_k=3)
"""

import os
from pathlib import Path
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings

from .embeddings import EmbeddingModel


class VectorStore:
    """
    ChromaDB-based vector store for document storage and retrieval.
    
    This class provides semantic search capabilities over a collection
    of mental health documents and resources.
    
    Attributes:
        embedding_model: Model used to generate embeddings
        collection_name: Name of the ChromaDB collection
        client: ChromaDB client instance
        collection: ChromaDB collection instance
    """
    
    def __init__(
        self,
        embedding_model: EmbeddingModel,
        collection_name: str = "mental_health_knowledge",
        persist_directory: Optional[str] = None
    ):
        """
        Initialize the vector store with ChromaDB.
        
        Args:
            embedding_model: EmbeddingModel instance for generating vectors.
            collection_name: Name for the ChromaDB collection.
            persist_directory: Directory to persist the database.
                             If None, uses in-memory storage.
        """
        self.embedding_model = embedding_model
        self.collection_name = collection_name
        
        # Set up persistence directory
        if persist_directory:
            self.persist_directory = Path(persist_directory)
            self.persist_directory.mkdir(parents=True, exist_ok=True)
            
            # Create persistent client
            self.client = chromadb.PersistentClient(
                path=str(self.persist_directory)
            )
            print(f"ChromaDB initialized with persistence at: {self.persist_directory}")
        else:
            # In-memory client for testing
            self.client = chromadb.Client()
            print("ChromaDB initialized in-memory (no persistence)")
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "Mental health support knowledge base"}
        )
        
        print(f"Collection '{collection_name}' ready. Documents: {self.collection.count()}")
    
    def add_documents(
        self,
        documents: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None,
        ids: Optional[List[str]] = None
    ) -> List[str]:
        """
        Add documents to the vector store.
        
        Args:
            documents: List of document texts to add.
            metadatas: Optional list of metadata dicts for each document.
            ids: Optional list of unique IDs. Auto-generated if not provided.
            
        Returns:
            List of document IDs that were added.
        """
        if not documents:
            return []
        
        # Generate IDs if not provided
        if ids is None:
            existing_count = self.collection.count()
            ids = [f"doc_{existing_count + i}" for i in range(len(documents))]
        
        # Generate default metadata if not provided
        if metadatas is None:
            metadatas = [{"source": "unknown"} for _ in documents]
        
        # Generate embeddings
        print(f"Generating embeddings for {len(documents)} documents...")
        embeddings = self.embedding_model.embed_documents(documents)
        
        # Add to collection
        self.collection.add(
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids
        )
        
        print(f"Added {len(documents)} documents. Total: {self.collection.count()}")
        return ids
    
    def add_document(
        self,
        document: str,
        metadata: Optional[Dict[str, Any]] = None,
        doc_id: Optional[str] = None
    ) -> str:
        """
        Add a single document to the vector store.
        
        Args:
            document: Document text to add.
            metadata: Optional metadata dict.
            doc_id: Optional unique ID.
            
        Returns:
            The document ID.
        """
        ids = self.add_documents(
            documents=[document],
            metadatas=[metadata] if metadata else None,
            ids=[doc_id] if doc_id else None
        )
        return ids[0]
    
    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        where: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant documents for a query.
        
        Args:
            query: User query text.
            top_k: Number of documents to retrieve.
            where: Optional metadata filter.
            
        Returns:
            List of dicts containing document, metadata, distance, and id.
        """
        if self.collection.count() == 0:
            print("Warning: Collection is empty. No documents to retrieve.")
            return []
        
        # Generate query embedding
        query_embedding = self.embedding_model.embed_query(query)
        
        # Query the collection
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, self.collection.count()),
            where=where,
            include=["documents", "metadatas", "distances"]
        )
        
        # Format results
        formatted_results = []
        for i in range(len(results["ids"][0])):
            formatted_results.append({
                "id": results["ids"][0][i],
                "document": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i],
                "relevance_score": 1 - results["distances"][0][i]  # Convert distance to similarity
            })
        
        return formatted_results
    
    def retrieve_context(
        self,
        query: str,
        top_k: int = 5,
        max_length: int = 4000
    ) -> str:
        """
        Retrieve and format context for RAG prompt building.
        
        Args:
            query: User query text.
            top_k: Number of documents to retrieve.
            max_length: Maximum total length of context.
            
        Returns:
            Formatted context string for prompt inclusion.
        """
        results = self.retrieve(query, top_k=top_k)
        
        if not results:
            return "No relevant information found in the knowledge base."
        
        # Build context string with length limit
        context_parts = []
        total_length = 0
        
        for i, result in enumerate(results, 1):
            doc_text = result["document"]
            source = result["metadata"].get("source", "Unknown")
            
            # Format this context piece
            piece = f"[Source {i}: {source}]\n{doc_text}\n"
            
            if total_length + len(piece) > max_length:
                break
            
            context_parts.append(piece)
            total_length += len(piece)
        
        return "\n".join(context_parts)
    
    def delete_documents(self, ids: List[str]) -> None:
        """
        Delete documents from the collection by ID.
        
        Args:
            ids: List of document IDs to delete.
        """
        self.collection.delete(ids=ids)
        print(f"Deleted {len(ids)} documents. Remaining: {self.collection.count()}")
    
    def clear_collection(self) -> None:
        """Delete all documents from the collection."""
        # Get all IDs and delete
        all_items = self.collection.get()
        if all_items["ids"]:
            self.collection.delete(ids=all_items["ids"])
        print(f"Collection cleared. Documents: {self.collection.count()}")
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the collection.
        
        Returns:
            Dict with collection statistics.
        """
        return {
            "name": self.collection_name,
            "document_count": self.collection.count(),
            "persist_directory": str(self.persist_directory) if hasattr(self, 'persist_directory') else None
        }


# Example usage
if __name__ == "__main__":
    from .embeddings import EmbeddingModel
    
    print("=" * 50)
    print("Vector Store Test")
    print("=" * 50)
    
    # Initialize
    embedder = EmbeddingModel()
    store = VectorStore(embedder, collection_name="test_collection")
    
    # Clear any existing data
    store.clear_collection()
    
    # Sample mental health documents
    sample_docs = [
        "Anxiety is a feeling of worry, nervousness, or unease about something with an uncertain outcome. Common symptoms include restlessness, rapid heartbeat, and difficulty concentrating. Breathing exercises and mindfulness can help manage anxiety symptoms.",
        
        "Depression is more than just feeling sad. It's a persistent feeling of sadness and loss of interest that affects how you feel, think, and handle daily activities. If you're experiencing depression, it's important to reach out to a mental health professional.",
        
        "Practicing self-care is essential for mental health. This includes getting adequate sleep (7-9 hours), eating nutritious foods, exercising regularly, and maintaining social connections. Small daily habits can make a big difference.",
        
        "Mindfulness meditation involves paying attention to the present moment without judgment. Research shows it can reduce stress, anxiety, and symptoms of depression. Start with just 5 minutes daily and gradually increase.",
        
        "Cognitive Behavioral Therapy (CBT) is an evidence-based treatment that helps people identify and change negative thought patterns. It's effective for anxiety, depression, and many other conditions. A trained therapist can guide you through this process."
    ]
    
    sample_metadata = [
        {"source": "anxiety_guide", "topic": "anxiety"},
        {"source": "depression_info", "topic": "depression"},
        {"source": "self_care_guide", "topic": "wellness"},
        {"source": "mindfulness_article", "topic": "mindfulness"},
        {"source": "therapy_guide", "topic": "treatment"}
    ]
    
    # Add documents
    store.add_documents(sample_docs, sample_metadata)
    
    # Test retrieval
    print("\n" + "-" * 50)
    print("Testing retrieval...")
    
    query = "How can I manage my anxiety?"
    results = store.retrieve(query, top_k=3)
    
    print(f"\nQuery: '{query}'")
    print(f"Top {len(results)} results:")
    
    for i, result in enumerate(results, 1):
        print(f"\n{i}. [Score: {result['relevance_score']:.3f}] {result['metadata']['source']}")
        print(f"   {result['document'][:100]}...")
    
    # Test context retrieval
    print("\n" + "-" * 50)
    print("Testing context retrieval...")
    
    context = store.retrieve_context("I've been feeling really down lately")
    print(f"\nContext for prompt:\n{context[:500]}...")
    
    # Print stats
    print("\n" + "-" * 50)
    print("Collection Stats:", store.get_collection_stats())
