"""
Embeddings Module
=================

Handles text embedding using sentence-transformers.
Uses the all-mpnet-base-v2 model for high-quality semantic embeddings.

Usage:
    from src.embeddings import EmbeddingModel
    
    embedder = EmbeddingModel()
    vector = embedder.embed_text("How can I manage anxiety?")
    vectors = embedder.embed_texts(["text1", "text2", "text3"])
"""

from typing import List, Union
import numpy as np
from sentence_transformers import SentenceTransformer


class EmbeddingModel:
    """
    Text embedding model using sentence-transformers.
    
    This class provides a clean interface for embedding text into
    dense vectors suitable for semantic search and retrieval.
    
    Attributes:
        model_name: Name of the sentence-transformer model
        model: Loaded SentenceTransformer instance
        embedding_dim: Dimension of output embeddings
    """
    
    def __init__(self, model_name: str = "all-mpnet-base-v2"):
        """
        Initialize the embedding model.
        
        Args:
            model_name: Name of the sentence-transformer model to use.
                       Default is 'all-mpnet-base-v2' which provides
                       excellent quality for semantic similarity tasks.
        """
        self.model_name = model_name
        print(f"Loading embedding model: {model_name}...")
        self.model = SentenceTransformer(model_name)
        self.embedding_dim = self.model.get_sentence_embedding_dimension()
        print(f"Model loaded. Embedding dimension: {self.embedding_dim}")
    
    def embed_text(self, text: str) -> List[float]:
        """
        Embed a single text string into a dense vector.
        
        Args:
            text: The text to embed.
            
        Returns:
            List of floats representing the embedding vector.
        """
        if not text or not text.strip():
            raise ValueError("Cannot embed empty text")
        
        # Generate embedding
        embedding = self.model.encode(text, convert_to_numpy=True)
        
        # Convert to list for JSON serialization compatibility
        return embedding.tolist()
    
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        Embed multiple texts into dense vectors.
        
        This is more efficient than calling embed_text multiple times
        as it batches the computation.
        
        Args:
            texts: List of texts to embed.
            
        Returns:
            List of embedding vectors (each a list of floats).
        """
        if not texts:
            return []
        
        # Filter empty texts and track indices
        valid_texts = []
        valid_indices = []
        for i, text in enumerate(texts):
            if text and text.strip():
                valid_texts.append(text)
                valid_indices.append(i)
        
        if not valid_texts:
            raise ValueError("All provided texts are empty")
        
        # Generate embeddings in batch
        embeddings = self.model.encode(valid_texts, convert_to_numpy=True)
        
        # Convert to list format
        return [emb.tolist() for emb in embeddings]
    
    def compute_similarity(
        self, 
        text1: str, 
        text2: str
    ) -> float:
        """
        Compute cosine similarity between two texts.
        
        Args:
            text1: First text.
            text2: Second text.
            
        Returns:
            Cosine similarity score between 0 and 1.
        """
        emb1 = np.array(self.embed_text(text1))
        emb2 = np.array(self.embed_text(text2))
        
        # Compute cosine similarity
        similarity = np.dot(emb1, emb2) / (
            np.linalg.norm(emb1) * np.linalg.norm(emb2)
        )
        
        return float(similarity)
    
    def embed_query(self, query: str) -> List[float]:
        """
        Embed a user query for retrieval.
        
        This is an alias for embed_text, provided for API clarity
        when working with RAG pipelines.
        
        Args:
            query: User query text.
            
        Returns:
            Embedding vector for the query.
        """
        return self.embed_text(query)
    
    def embed_documents(self, documents: List[str]) -> List[List[float]]:
        """
        Embed documents for storage in vector database.
        
        This is an alias for embed_texts, provided for API clarity
        when working with RAG pipelines.
        
        Args:
            documents: List of document texts to embed.
            
        Returns:
            List of embedding vectors.
        """
        return self.embed_texts(documents)


if __name__ == "__main__":
    embedder = EmbeddingModel()
    
    print("\n" + "=" * 50)
    print("Embedding Model Test")
    print("=" * 50)
    
    test_text = "How can I cope with feelings of anxiety?"
    embedding = embedder.embed_text(test_text)
    print(f"\nText: '{test_text}'")
    print(f"Embedding dimension: {len(embedding)}")
    print(f"First 5 values: {embedding[:5]}")
    
    # Test batch embedding
    test_texts = [
        "Managing stress through mindfulness",
        "Signs of depression and when to seek help",
        "Building healthy sleep habits"
    ]
    embeddings = embedder.embed_texts(test_texts)
    print(f"\nBatch embedding of {len(test_texts)} texts completed")
    
    # Test similarity
    similar_texts = [
        "I feel anxious all the time",
        "Anxiety is overwhelming me"
    ]
    different_text = "I love playing basketball"
    
    sim_score = embedder.compute_similarity(similar_texts[0], similar_texts[1])
    diff_score = embedder.compute_similarity(similar_texts[0], different_text)
    
    print(f"\nSimilarity Tests:")
    print(f"Similar texts similarity: {sim_score:.4f}")
    print(f"Different texts similarity: {diff_score:.4f}")
