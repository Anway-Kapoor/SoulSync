"""
Retriever Module
================

Optimized retrieval layer for semantic search over the knowledge base.
Provides advanced retrieval strategies beyond simple similarity search.

This module implements:
1. Top-k similarity retrieval
2. Metadata-based filtering
3. Relevance score thresholding
4. Retrieval result re-ranking
5. Hybrid search capabilities (dense + sparse)

Usage:
    from src.retriever import Retriever
    from src.embeddings import EmbeddingModel
    from src.vector_store import VectorStore
    
    embedder = EmbeddingModel()
    store = VectorStore(embedder)
    retriever = Retriever(store, embedder)
    
    results = retriever.retrieve(
        query="managing anxiety",
        top_k=5,
        min_score=0.5
    )
"""

from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
import re


@dataclass
class RetrievalResult:
    """
    Structured retrieval result with relevance metadata.
    
    Attributes:
        document_id: Unique identifier for the document
        text: Retrieved document text
        score: Relevance score (0-1, higher is better)
        metadata: Document metadata
        rank: Position in retrieval results (1-based)
    """
    document_id: str
    text: str
    score: float
    metadata: Dict[str, Any]
    rank: int
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'id': self.document_id,
            'text': self.text,
            'score': self.score,
            'metadata': self.metadata,
            'rank': self.rank
        }


class Retriever:
    """
    Advanced retrieval system for RAG pipeline.
    
    Provides semantic search with filtering, scoring, and re-ranking
    capabilities to ensure high-quality context retrieval.
    
    Attributes:
        vector_store: ChromaDB vector store instance
        embedding_model: Embedding model for query encoding
        default_top_k: Default number of results to retrieve
        min_score: Minimum relevance score threshold
    """
    
    def __init__(
        self,
        vector_store,  # VectorStore instance
        embedding_model,  # EmbeddingModel instance
        default_top_k: int = 5,
        min_score: float = 0.3
    ):
        """
        Initialize the retriever.
        
        Args:
            vector_store: VectorStore instance for document storage.
            embedding_model: EmbeddingModel for query encoding.
            default_top_k: Default number of results to retrieve.
            min_score: Minimum similarity score (0-1) for results.
        """
        self.vector_store = vector_store
        self.embedding_model = embedding_model
        self.default_top_k = default_top_k
        self.min_score = min_score
    
    def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        min_score: Optional[float] = None,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[RetrievalResult]:
        """
        Retrieve relevant documents for a query.
        
        Args:
            query: User query text.
            top_k: Number of results to retrieve (uses default if None).
            min_score: Minimum relevance score threshold.
            filter_metadata: Optional metadata filters (e.g., {'topic': 'anxiety'}).
            
        Returns:
            List of RetrievalResult objects, ranked by relevance.
        """
        k = top_k or self.default_top_k
        score_threshold = min_score if min_score is not None else self.min_score
        
        # Retrieve from vector store
        raw_results = self.vector_store.retrieve(
            query=query,
            top_k=k * 2,  # Retrieve more than needed for filtering
            where=filter_metadata
        )
        
        # Filter by score and convert to RetrievalResult
        filtered_results = []
        for result in raw_results:
            relevance_score = result.get('relevance_score', 0)
            
            if relevance_score >= score_threshold:
                filtered_results.append(
                    RetrievalResult(
                        document_id=result['id'],
                        text=result['document'],
                        score=relevance_score,
                        metadata=result['metadata'],
                        rank=len(filtered_results) + 1
                    )
                )
        
        # Update ranks after filtering
        for i, result in enumerate(filtered_results, 1):
            result.rank = i
        
        # Return top-k after filtering
        return filtered_results[:k]
    
    def retrieve_with_reranking(
        self,
        query: str,
        top_k: int = 5,
        rerank_top_n: int = 20,
        keyword_boost: float = 0.1
    ) -> List[RetrievalResult]:
        """
        Retrieve and re-rank results using hybrid scoring.
        
        Combines semantic similarity with keyword matching for improved
        relevance, especially useful for specific questions.
        
        Args:
            query: User query text.
            top_k: Final number of results to return.
            rerank_top_n: Number of candidates to retrieve before re-ranking.
            keyword_boost: Score boost for keyword matches (0-1).
            
        Returns:
            Re-ranked list of RetrievalResult objects.
        """
        # Initial retrieval with larger candidate pool
        candidates = self.retrieve(query=query, top_k=rerank_top_n, min_score=0.2)
        
        if not candidates:
            return []
        
        # Extract query keywords (simple tokenization)
        query_keywords = set(self._extract_keywords(query))
        
        # Re-score with keyword matching
        for result in candidates:
            doc_keywords = set(self._extract_keywords(result.text))
            
            # Calculate keyword overlap
            overlap = len(query_keywords & doc_keywords)
            max_overlap = len(query_keywords)
            
            if max_overlap > 0:
                keyword_score = overlap / max_overlap
                # Boost the original score
                result.score = min(1.0, result.score + (keyword_score * keyword_boost))
        
        # Re-sort by updated scores
        candidates.sort(key=lambda x: x.score, reverse=True)
        
        # Update ranks
        for i, result in enumerate(candidates[:top_k], 1):
            result.rank = i
        
        return candidates[:top_k]
    
    def _extract_keywords(self, text: str) -> List[str]:
        """
        Extract meaningful keywords from text.
        
        Args:
            text: Text to extract keywords from.
            
        Returns:
            List of lowercase keywords.
        """
        # Simple keyword extraction - remove common stopwords
        stopwords = {
            'a', 'an', 'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
            'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
            'could', 'should', 'may', 'might', 'can', 'i', 'me', 'my', 'you',
            'your', 'he', 'she', 'it', 'we', 'they', 'them', 'this', 'that'
        }
        
        # Extract words
        words = re.findall(r'\b\w+\b', text.lower())
        
        # Filter stopwords and short words
        keywords = [w for w in words if w not in stopwords and len(w) > 2]
        
        return keywords
    
    def retrieve_by_topic(
        self,
        query: str,
        topic: str,
        top_k: int = 5
    ) -> List[RetrievalResult]:
        """
        Retrieve documents filtered by topic.
        
        Args:
            query: User query text.
            topic: Topic to filter by (must match metadata).
            top_k: Number of results to retrieve.
            
        Returns:
            List of RetrievalResult objects from specified topic.
        """
        return self.retrieve(
            query=query,
            top_k=top_k,
            filter_metadata={'topic': topic}
        )
    
    def retrieve_diverse(
        self,
        query: str,
        top_k: int = 5,
        diversity_penalty: float = 0.3
    ) -> List[RetrievalResult]:
        """
        Retrieve diverse results to avoid redundancy.
        
        Uses Maximal Marginal Relevance (MMR) approach to balance
        relevance with diversity.
        
        Args:
            query: User query text.
            top_k: Number of diverse results to return.
            diversity_penalty: How much to penalize similar documents (0-1).
            
        Returns:
            List of diverse RetrievalResult objects.
        """
        # Retrieve larger candidate pool
        candidates = self.retrieve(query=query, top_k=top_k * 3, min_score=0.2)
        
        if not candidates:
            return []
        
        # MMR selection
        selected = [candidates[0]]  # Start with top result
        remaining = candidates[1:]
        
        while len(selected) < top_k and remaining:
            best_score = -1
            best_idx = 0
            
            for i, candidate in enumerate(remaining):
                # Calculate max similarity to already selected docs
                max_sim = 0
                for selected_doc in selected:
                    # Use simple text overlap as similarity measure
                    sim = self._text_similarity(candidate.text, selected_doc.text)
                    max_sim = max(max_sim, sim)
                
                # MMR score: relevance - diversity_penalty * similarity
                mmr_score = candidate.score - (diversity_penalty * max_sim)
                
                if mmr_score > best_score:
                    best_score = mmr_score
                    best_idx = i
            
            selected.append(remaining.pop(best_idx))
        
        # Update ranks
        for i, result in enumerate(selected, 1):
            result.rank = i
        
        return selected
    
    def _text_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate simple text similarity based on word overlap.
        
        Args:
            text1: First text.
            text2: Second text.
            
        Returns:
            Similarity score (0-1).
        """
        words1 = set(self._extract_keywords(text1))
        words2 = set(self._extract_keywords(text2))
        
        if not words1 or not words2:
            return 0.0
        
        intersection = len(words1 & words2)
        union = len(words1 | words2)
        
        return intersection / union if union > 0 else 0.0
    
    def format_context(
        self,
        results: List[RetrievalResult],
        max_length: int = 4000,
        include_sources: bool = True
    ) -> str:
        """
        Format retrieval results into context string for LLM.
        
        Args:
            results: List of retrieval results.
            max_length: Maximum total character length.
            include_sources: Whether to include source attribution.
            
        Returns:
            Formatted context string.
        """
        if not results:
            return "No relevant information found in the knowledge base."
        
        context_parts = []
        total_length = 0
        
        for result in results:
            # Format this piece
            if include_sources:
                source = result.metadata.get('source', 'Unknown')
                topic = result.metadata.get('topic', '')
                header = f"[Source: {source}"
                if topic:
                    header += f" | Topic: {topic}"
                header += f" | Relevance: {result.score:.2f}]"
                
                piece = f"{header}\n{result.text}\n"
            else:
                piece = f"{result.text}\n"
            
            # Check length limit
            if total_length + len(piece) > max_length:
                break
            
            context_parts.append(piece)
            total_length += len(piece)
        
        return "\n".join(context_parts)
    
    def get_retrieval_stats(
        self,
        results: List[RetrievalResult]
    ) -> Dict[str, Any]:
        """
        Get statistics about retrieval results.
        
        Args:
            results: List of retrieval results.
            
        Returns:
            Dictionary with statistics.
        """
        if not results:
            return {
                'num_results': 0,
                'avg_score': 0.0,
                'min_score': 0.0,
                'max_score': 0.0
            }
        
        scores = [r.score for r in results]
        
        # Topic distribution
        topics = {}
        for r in results:
            topic = r.metadata.get('topic', 'unknown')
            topics[topic] = topics.get(topic, 0) + 1
        
        return {
            'num_results': len(results),
            'avg_score': sum(scores) / len(scores),
            'min_score': min(scores),
            'max_score': max(scores),
            'topic_distribution': topics
        }


# Example usage and testing
if __name__ == "__main__":
    from .embeddings import EmbeddingModel
    from .vector_store import VectorStore
    
    print("=" * 60)
    print("Retriever Test")
    print("=" * 60)
    
    # Initialize components
    embedder = EmbeddingModel()
    store = VectorStore(embedder, collection_name="test_retriever")
    retriever = Retriever(store, embedder, default_top_k=3, min_score=0.4)
    
    # Clear and add test data
    store.clear_collection()
    
    test_docs = [
        "Anxiety is characterized by persistent worry and fear. Common symptoms include restlessness, rapid heartbeat, and difficulty concentrating.",
        "Depression involves persistent sadness and loss of interest. It affects sleep, appetite, and daily functioning.",
        "Cognitive Behavioral Therapy (CBT) helps identify and change negative thought patterns. It's highly effective for anxiety and depression.",
        "Mindfulness meditation reduces stress and improves emotional regulation. Practice daily for best results.",
        "Regular exercise releases endorphins and improves mood. Aim for 30 minutes of activity most days.",
    ]
    
    test_metadata = [
        {"source": "anxiety_guide", "topic": "anxiety"},
        {"source": "depression_guide", "topic": "depression"},
        {"source": "therapy_guide", "topic": "treatment"},
        {"source": "mindfulness_guide", "topic": "mindfulness"},
        {"source": "exercise_guide", "topic": "wellness"},
    ]
    
    store.add_documents(test_docs, test_metadata)
    
    # Test basic retrieval
    print("\n--- Basic Retrieval ---")
    query = "How can I manage my anxiety?"
    results = retriever.retrieve(query, top_k=3)
    
    print(f"Query: '{query}'")
    print(f"Retrieved {len(results)} results:\n")
    
    for result in results:
        print(f"{result.rank}. [Score: {result.score:.3f}] {result.metadata['topic']}")
        print(f"   {result.text[:80]}...")
        print()
    
    # Test retrieval with re-ranking
    print("\n--- Re-ranking Test ---")
    reranked = retriever.retrieve_with_reranking(query, top_k=3)
    print(f"Re-ranked {len(reranked)} results")
    for r in reranked:
        print(f"{r.rank}. [Score: {r.score:.3f}] {r.metadata['source']}")
    
    # Test topic filtering
    print("\n--- Topic Filtering ---")
    topic_results = retriever.retrieve_by_topic(query, topic="anxiety", top_k=2)
    print(f"Results for topic 'anxiety': {len(topic_results)}")
    
    # Test diverse retrieval
    print("\n--- Diverse Retrieval ---")
    diverse = retriever.retrieve_diverse(query, top_k=3)
    print(f"Diverse results: {len(diverse)}")
    
    # Test context formatting
    print("\n--- Context Formatting ---")
    context = retriever.format_context(results, max_length=500)
    print(f"Formatted context ({len(context)} chars):")
    print(context[:300] + "...")
    
    # Test statistics
    print("\n--- Retrieval Statistics ---")
    stats = retriever.get_retrieval_stats(results)
    for key, value in stats.items():
        print(f"{key}: {value}")
