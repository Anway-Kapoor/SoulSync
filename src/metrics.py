"""
RAG Metrics Module
==================

Comprehensive metrics for evaluating RAG system performance.

This module implements:
1. Context Relevance Score - How relevant retrieved context is to the query
2. Answer Faithfulness Score - How grounded the answer is in context
3. Retrieval Precision - Quality of retrieved results above threshold

Usage:
    from src.metrics import MetricsCalculator, RAGMetrics
    
    calculator = MetricsCalculator(embedding_model)
    metrics = calculator.calculate_all_metrics(
        query="How to manage anxiety?",
        retrieved_docs=results,
        generated_answer=response,
        retrieval_scores=[0.8, 0.7, 0.6]
    )
    print(f"Context Relevance: {metrics.context_relevance}")
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import re
import numpy as np


@dataclass
class RAGMetrics:
    """
    Container for RAG evaluation metrics.
    
    Attributes:
        context_relevance: Score 0-1 indicating context relevance to query
        answer_faithfulness: Score 0-1 indicating answer grounding in context
        retrieval_precision: Ratio of relevant docs above threshold
        retrieval_time_ms: Time for retrieval step in milliseconds
        llm_generation_time_ms: Time for LLM generation in milliseconds
        total_time_ms: Total end-to-end time in milliseconds
        num_retrieved: Number of documents retrieved
        avg_retrieval_score: Average similarity score of retrieved docs
    """
    context_relevance: float = 0.0
    answer_faithfulness: float = 0.0
    retrieval_precision: float = 0.0
    retrieval_time_ms: float = 0.0
    llm_generation_time_ms: float = 0.0
    total_time_ms: float = 0.0
    num_retrieved: int = 0
    avg_retrieval_score: float = 0.0
    retrieval_scores: List[float] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert metrics to dictionary."""
        return {
            "context_relevance": round(self.context_relevance, 4),
            "answer_faithfulness": round(self.answer_faithfulness, 4),
            "retrieval_precision": round(self.retrieval_precision, 4),
            "retrieval_time_ms": round(self.retrieval_time_ms, 2),
            "llm_generation_time_ms": round(self.llm_generation_time_ms, 2),
            "total_time_ms": round(self.total_time_ms, 2),
            "num_retrieved": self.num_retrieved,
            "avg_retrieval_score": round(self.avg_retrieval_score, 4),
            "retrieval_scores": [round(s, 4) for s in self.retrieval_scores]
        }


class MetricsCalculator:
    """
    Calculator for RAG evaluation metrics.
    
    Provides methods to compute various quality metrics for RAG systems
    including context relevance, answer faithfulness, and retrieval precision.
    """
    
    def __init__(self, embedding_model=None):
        """
        Initialize the metrics calculator.
        
        Args:
            embedding_model: Optional embedding model for semantic similarity.
        """
        self.embedding_model = embedding_model
    
    def calculate_context_relevance(
        self,
        query: str,
        retrieved_texts: List[str],
        retrieval_scores: Optional[List[float]] = None
    ) -> float:
        """
        Calculate context relevance score.
        
        Measures how relevant the retrieved context is to the query.
        Uses retrieval scores if available, otherwise uses keyword overlap.
        
        Args:
            query: User query text
            retrieved_texts: List of retrieved document texts
            retrieval_scores: Optional list of similarity scores
            
        Returns:
            Relevance score between 0 and 1
        """
        if not retrieved_texts:
            return 0.0
        
        # If we have retrieval scores, use weighted average
        if retrieval_scores and len(retrieval_scores) > 0:
            # Weight higher ranked documents more
            weights = [1 / (i + 1) for i in range(len(retrieval_scores))]
            weighted_sum = sum(s * w for s, w in zip(retrieval_scores, weights))
            total_weight = sum(weights)
            return min(1.0, weighted_sum / total_weight)
        
        # Fallback: keyword overlap analysis
        query_words = set(self._extract_keywords(query))
        if not query_words:
            return 0.0
        
        relevance_scores = []
        for text in retrieved_texts:
            text_words = set(self._extract_keywords(text))
            if text_words:
                overlap = len(query_words & text_words)
                relevance = overlap / len(query_words)
                relevance_scores.append(min(1.0, relevance))
        
        return np.mean(relevance_scores) if relevance_scores else 0.0
    
    def calculate_answer_faithfulness(
        self,
        generated_answer: str,
        context: str
    ) -> float:
        """
        Calculate answer faithfulness score.
        
        Measures how grounded the generated answer is in the provided context.
        Uses n-gram overlap and key phrase matching.
        
        Args:
            generated_answer: The LLM-generated response
            context: The retrieved context provided to the LLM
            
        Returns:
            Faithfulness score between 0 and 1
        """
        if not generated_answer or not context:
            return 0.0
        
        # Primary signal: word-level overlap (more robust)
        answer_words = set(self._extract_keywords(generated_answer))
        context_words = set(self._extract_keywords(context))
        
        if not answer_words:
            return 0.5  # Neutral if no keywords found
        
        word_overlap = len(answer_words & context_words) / len(answer_words)
        
        # Secondary signal: key phrase matching
        answer_phrases = self._extract_key_phrases(generated_answer)
        phrase_score = 0.0
        if answer_phrases:
            context_lower = context.lower()
            grounded_count = sum(1 for p in answer_phrases if p.lower() in context_lower)
            phrase_score = grounded_count / len(answer_phrases)
        
        # Weight word overlap higher (more robust than exact phrase matching)
        faithfulness = 0.7 * word_overlap + 0.3 * phrase_score
        
        return min(1.0, faithfulness)
    
    def calculate_retrieval_precision(
        self,
        retrieval_scores: List[float],
        threshold: float = 0.3
    ) -> float:
        """
        Calculate retrieval precision at threshold.
        
        Measures the proportion of retrieved documents that are
        above the relevance threshold.
        
        Args:
            retrieval_scores: List of similarity scores for retrieved docs
            threshold: Minimum score to consider a doc relevant
            
        Returns:
            Precision score between 0 and 1
        """
        if not retrieval_scores:
            return 0.0
        
        relevant_count = sum(1 for score in retrieval_scores if score >= threshold)
        return relevant_count / len(retrieval_scores)
    
    def calculate_all_metrics(
        self,
        query: str,
        retrieved_texts: List[str],
        generated_answer: str,
        context: str,
        retrieval_scores: List[float],
        retrieval_time_ms: float = 0.0,
        llm_generation_time_ms: float = 0.0,
        total_time_ms: float = 0.0,
        precision_threshold: float = 0.3
    ) -> RAGMetrics:
        """
        Calculate all RAG metrics for a single query.
        
        Args:
            query: User query text
            retrieved_texts: List of retrieved document texts
            generated_answer: The LLM-generated response
            context: Full context string provided to LLM
            retrieval_scores: Similarity scores for retrieved docs
            retrieval_time_ms: Time for retrieval step
            llm_generation_time_ms: Time for LLM generation
            total_time_ms: Total end-to-end time
            precision_threshold: Threshold for retrieval precision
            
        Returns:
            RAGMetrics object with all calculated metrics
        """
        context_relevance = self.calculate_context_relevance(
            query, retrieved_texts, retrieval_scores
        )
        
        answer_faithfulness = self.calculate_answer_faithfulness(
            generated_answer, context
        )
        
        retrieval_precision = self.calculate_retrieval_precision(
            retrieval_scores, precision_threshold
        )
        
        avg_score = np.mean(retrieval_scores) if retrieval_scores else 0.0
        
        return RAGMetrics(
            context_relevance=context_relevance,
            answer_faithfulness=answer_faithfulness,
            retrieval_precision=retrieval_precision,
            retrieval_time_ms=retrieval_time_ms,
            llm_generation_time_ms=llm_generation_time_ms,
            total_time_ms=total_time_ms,
            num_retrieved=len(retrieved_texts),
            avg_retrieval_score=avg_score,
            retrieval_scores=list(retrieval_scores)
        )
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract meaningful keywords from text."""
        # Simple tokenization - lowercase and split
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        
        # Filter out common stop words
        stop_words = {
            'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all',
            'can', 'had', 'her', 'was', 'one', 'our', 'out', 'has',
            'have', 'been', 'were', 'some', 'their', 'there', 'what',
            'when', 'who', 'will', 'with', 'would', 'this', 'that',
            'from', 'they', 'been', 'have', 'many', 'some', 'such',
            'than', 'them', 'then', 'these', 'through', 'into', 'more',
            'other', 'which', 'about', 'your', 'also', 'just', 'very'
        }
        
        return [w for w in words if w not in stop_words]
    
    def _extract_key_phrases(self, text: str) -> List[str]:
        """Extract key phrases (2-3 word combinations) from text."""
        words = text.split()
        phrases = []
        
        # Comprehensive stop words for mental health content
        stop_words = {
            'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'to', 'of',
            'and', 'or', 'in', 'on', 'at', 'for', 'with', 'by', 'from',
            'that', 'this', 'it', 'its', 'not', 'but', 'if', 'so', 'as',
            'you', 'your', 'can', 'may', 'will', 'would', 'could', 'should',
            'have', 'has', 'had', 'been', 'being', 'do', 'does', 'did',
            'about', 'also', 'just', 'very', 'more', 'most', 'some', 'any',
            'all', 'each', 'every', 'both', 'few', 'many', 'much', 'such',
            'than', 'too', 'into', 'through', 'during', 'before', 'after',
            'above', 'below', 'between', 'out', 'up', 'down', 'when',
            'where', 'why', 'how', 'what', 'which', 'who', 'whom',
            'there', 'here', 'then', 'them', 'they', 'their', 'these',
            'those', 'other', 'our', 'her', 'his', 'she', 'he', 'me',
            'my', 'we', 'us', 'i', 'really', 'like', 'well', 'even',
            'still', 'however', 'while', 'because', 'since', 'although',
            'though', 'whether', 'might', 'must', 'shall', 'need',
            'want', 'know', 'think', 'feel', 'make', 'take', 'come',
            'get', 'give', 'see', 'look', 'find', 'keep', 'let', 'say',
            'tell', 'try', 'ask', 'seem', 'help', 'show', 'hear',
            'play', 'run', 'move', 'live', 'believe', 'bring', 'happen',
            'write', 'provide', 'sit', 'stand', 'lose', 'pay', 'meet',
            'include', 'continue', 'set', 'learn', 'change', 'lead',
            'understand', 'watch', 'follow', 'stop', 'create', 'speak',
            'read', 'allow', 'add', 'spend', 'grow', 'open', 'walk',
        }
        
        # Get bigrams that don't contain stop words
        for i in range(len(words) - 1):
            w1 = words[i].lower().strip('.,!?;:\"\'-*()')  
            w2 = words[i + 1].lower().strip('.,!?;:\"\'-*()')  
            
            if w1 not in stop_words and w2 not in stop_words:
                if len(w1) >= 3 and len(w2) >= 3:
                    phrases.append(f"{w1} {w2}")
        
        # Also add single important words (domain-specific terms)
        for word in words:
            clean_word = word.lower().strip('.,!?;:\"\'-*()')  
            if len(clean_word) >= 5 and clean_word not in stop_words:
                phrases.append(clean_word)
        
        return phrases[:30]  # Limit to top 30 phrases


def aggregate_metrics(metrics_list: List[RAGMetrics]) -> Dict[str, Any]:
    """
    Aggregate multiple RAGMetrics into summary statistics.
    
    Args:
        metrics_list: List of RAGMetrics from multiple queries
        
    Returns:
        Dictionary with aggregate statistics
    """
    if not metrics_list:
        return {}
    
    return {
        "num_queries": len(metrics_list),
        "context_relevance": {
            "mean": np.mean([m.context_relevance for m in metrics_list]),
            "std": np.std([m.context_relevance for m in metrics_list]),
            "min": min(m.context_relevance for m in metrics_list),
            "max": max(m.context_relevance for m in metrics_list)
        },
        "answer_faithfulness": {
            "mean": np.mean([m.answer_faithfulness for m in metrics_list]),
            "std": np.std([m.answer_faithfulness for m in metrics_list]),
            "min": min(m.answer_faithfulness for m in metrics_list),
            "max": max(m.answer_faithfulness for m in metrics_list)
        },
        "retrieval_precision": {
            "mean": np.mean([m.retrieval_precision for m in metrics_list]),
            "std": np.std([m.retrieval_precision for m in metrics_list]),
            "min": min(m.retrieval_precision for m in metrics_list),
            "max": max(m.retrieval_precision for m in metrics_list)
        },
        "latency": {
            "avg_total_ms": np.mean([m.total_time_ms for m in metrics_list]),
            "avg_retrieval_ms": np.mean([m.retrieval_time_ms for m in metrics_list]),
            "avg_llm_ms": np.mean([m.llm_generation_time_ms for m in metrics_list])
        }
    }
