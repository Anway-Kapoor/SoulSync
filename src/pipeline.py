"""
Production RAG Pipeline
========================

Complete end-to-end RAG pipeline orchestrator for mental health support.
Integrates all modular components into a cohesive, production-ready system.

This pipeline orchestrates:
1. Data ingestion and processing
2. Text chunking and embedding
3. Vector storage and retrieval
4. Prompt construction
5. LLM generation with safety checks
6. Response validation and formatting

Usage:
    from src.pipeline import ProductionRAGPipeline
    from src.config import Config
    
    config = Config()
    pipeline = ProductionRAGPipeline(config)
    
    # Initialize knowledge base
    pipeline.ingest_and_index("data/knowledge_base.json")
    
    # Generate responses
    response = pipeline.query("How can I manage anxiety?")
"""

import logging
import time
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path

from .config import Config
from .embeddings import EmbeddingModel
from .vector_store import VectorStore
from .retriever import Retriever
from .prompt_builder import PromptBuilder, ConversationMessage
from .llm_gemini import GeminiLLM
from .safety import SafetyChecker
from .chunking import TextChunker
from .ingestion import MentalHealthDataIngestion


class ProductionRAGPipeline:
    """
    Production-grade RAG pipeline for mental health support.
    
    Fully modular architecture with:
    - Clean separation of concerns
    - Comprehensive error handling
    - Logging and monitoring
    - Safety-first design
    - Scalable components
    
    Attributes:
        config: System configuration
        embedding_model: Text embedding model
        vector_store: Document vector database
        retriever: Semantic search retriever
        prompt_builder: Prompt construction
        llm: Gemini LLM interface
        safety_checker: Crisis detection and safety
        chunker: Text chunking
        ingestion: Data ingestion
        logger: Logging instance
    """
    
    def __init__(
        self,
        config: Optional[Config] = None,
        persist_directory: Optional[str] = None,
        enable_logging: bool = True
    ):
        """
        Initialize the production RAG pipeline.
        
        Args:
            config: Configuration instance (creates default if None).
            persist_directory: ChromaDB persistence directory.
            enable_logging: Whether to enable logging.
        """
        # Load configuration
        self.config = config or Config()
        
        # Set up logging
        if enable_logging:
            self._setup_logging()
        self.logger = logging.getLogger(__name__)
        
        self.logger.info("Initializing Production RAG Pipeline...")
        self.logger.info("=" * 60)
        
        # Initialize components
        self._initialize_components(persist_directory)
        
        self.logger.info("=" * 60)
        self.logger.info("Production RAG Pipeline ready!")
    
    def _setup_logging(self):
        """Configure logging for the pipeline."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler('rag_pipeline.log')
            ]
        )
    
    def _initialize_components(self, persist_directory: Optional[str]):
        """Initialize all pipeline components."""
        
        # 1. Embedding Model
        self.logger.info("Loading embedding model...")
        self.embedding_model = EmbeddingModel(self.config.embedding_model)
        
        # 2. Vector Store
        self.logger.info("Initializing vector store...")
        persist_dir = persist_directory or self.config.chroma_persist_dir
        self.vector_store = VectorStore(
            embedding_model=self.embedding_model,
            persist_directory=persist_dir
        )
        
        # 3. Retriever
        self.logger.info("Setting up retriever...")
        self.retriever = Retriever(
            vector_store=self.vector_store,
            embedding_model=self.embedding_model,
            default_top_k=self.config.retrieval_top_k,
            min_score=0.2
        )
        
        # 4. Prompt Builder
        self.logger.info("Initializing prompt builder...")
        self.prompt_builder = PromptBuilder(
            config=self.config,
            max_context_tokens=self.config.max_context_length
        )
        
        # 5. LLM
        self.logger.info("Configuring Gemini LLM...")
        try:
            self.llm = GeminiLLM(self.config)
        except Exception as e:
            self.logger.warning(f"LLM initialization failed: {e}")
            self.llm = None
        
        # 6. Safety Checker
        self.logger.info("Loading safety checker...")
        self.safety_checker = SafetyChecker(self.config)
        
        # 7. Text Chunker
        self.logger.info("Setting up text chunker...")
        self.chunker = TextChunker(
            chunk_size=150,
            overlap=30,
            min_chunk_size=30
        )
        
        # 8. Data Ingestion
        self.logger.info("Initializing data ingestion...")
        cache_dir = Path(self.config.chroma_persist_dir).parent / "cache"
        self.ingestion = MentalHealthDataIngestion(cache_dir=str(cache_dir))
    
    def ingest_and_index(
        self,
        source: str,
        source_type: str = "json"
    ) -> int:
        """
        Ingest data from source and index into vector store.
        
        Args:
            source: Path to data source (JSON file, directory, etc.).
            source_type: Type of source ('json', 'text', 'api').
            
        Returns:
            Number of chunks indexed.
        """
        self.logger.info(f"Starting data ingestion from {source}...")
        
        try:
            # Load documents based on source type
            if source_type == "json":
                documents = self.ingestion.load_from_json(source)
            elif source_type == "text":
                doc = self.ingestion.load_from_text_file(source)
                documents = [doc]
            elif source_type == "api":
                documents = self.ingestion.fetch_all()
            else:
                raise ValueError(f"Unknown source type: {source_type}")
            
            if not documents:
                self.logger.warning("No documents loaded")
                return 0
            
            self.logger.info(f"Loaded {len(documents)} documents")
            
            # Convert to dict format for chunking
            doc_dicts = []
            for doc in documents:
                metadata = doc.metadata or {}
                doc_dicts.append({
                    'text': doc.text,
                    'metadata': metadata,
                    'id': metadata.get('id', f"{doc.source}_{len(doc_dicts)}")
                })
            
            # Chunk documents
            self.logger.info("Chunking documents...")
            texts, metadatas, ids = self.chunker.chunk_documents(doc_dicts)
            
            self.logger.info(f"Created {len(texts)} chunks")
            
            # Index into vector store
            self.logger.info("Indexing into vector store...")
            self.vector_store.add_documents(texts, metadatas, ids)
            
            self.logger.info(f"Successfully indexed {len(texts)} chunks")
            return len(texts)
            
        except Exception as e:
            self.logger.error(f"Ingestion failed: {e}")
            raise
    
    def query(
        self,
        question: str,
        conversation_history: Optional[List[ConversationMessage]] = None,
        top_k: Optional[int] = None,
        use_reranking: bool = True
    ) -> Tuple[str, Dict[str, Any]]:
        """
        Process a user query through the full RAG pipeline.
        
        Pipeline flow:
        1. Crisis detection
        2. Semantic retrieval
        3. Prompt construction
        4. LLM generation
        5. Safety validation
        
        Args:
            question: User's question or message.
            conversation_history: Optional conversation context.
            top_k: Number of documents to retrieve.
            use_reranking: Whether to use retrieval re-ranking.
            
        Returns:
            Tuple of (response_text, metadata_dict).
        """
        self.logger.info(f"Processing query: {question[:100]}...")
        
        # Start total timing
        total_start_time = time.perf_counter()
        
        metadata = {
            "query": question,
            "timestamp": None,
            "crisis_detected": False,
            "retrieval_count": 0,
            "llm_called": False,
            "error": None,
            "retrieval_time_ms": 0.0,
            "llm_generation_time_ms": 0.0,
            "total_time_ms": 0.0
        }
        
        try:
            # Step 1: Crisis Detection
            self.logger.info("Checking for crisis indicators...")
            crisis_result = self.safety_checker.detect_crisis(question)
            
            if crisis_result.is_crisis and crisis_result.confidence >= self.config.crisis_threshold:
                self.logger.warning(f"CRISIS DETECTED: {crisis_result.severity}")
                metadata["crisis_detected"] = True
                metadata["crisis_severity"] = crisis_result.severity
                metadata["crisis_confidence"] = crisis_result.confidence
                
                response = self.safety_checker.get_crisis_response(crisis_result)
                return response, metadata
            
            # Step 2: Semantic Retrieval
            self.logger.info("Retrieving relevant context...")
            retrieval_start_time = time.perf_counter()
            
            k = top_k or self.config.retrieval_top_k
            
            if use_reranking:
                results = self.retriever.retrieve_with_reranking(
                    query=question,
                    top_k=k
                )
            else:
                results = self.retriever.retrieve(
                    query=question,
                    top_k=k
                )
            
            metadata["retrieval_time_ms"] = (time.perf_counter() - retrieval_start_time) * 1000
            metadata["retrieval_count"] = len(results)
            metadata["retrieval_scores"] = [r.score for r in results]
            metadata["retrieved_texts"] = [r.text for r in results]
            
            # Format context
            context = self.retriever.format_context(results)
            self.logger.info(f"Retrieved {len(results)} relevant documents")
            
            # Step 3: Prompt Construction
            self.logger.info("Building prompt...")
            if context and len(context.strip()) > 0:
                prompt = self.prompt_builder.build_rag_prompt(
                    query=question,
                    context=context,
                    conversation_history=conversation_history
                )
            else:
                prompt = self.prompt_builder.build_no_context_prompt(question)
            
            metadata["prompt_length"] = len(prompt)
            
            # Step 4: LLM Generation
            if not self.llm:
                return "LLM not configured. Please check your API key.", metadata
            
            self.logger.info("Generating response with LLM...")
            metadata["llm_called"] = True
            llm_start_time = time.perf_counter()
            
            generation_result = self.llm.generate(prompt)
            
            metadata["llm_generation_time_ms"] = (time.perf_counter() - llm_start_time) * 1000
            
            if not generation_result.success:
                self.logger.error(f"LLM generation failed: {generation_result.error}")
                metadata["error"] = generation_result.error
                return self.llm.generate_safe(prompt), metadata
            
            response_text = generation_result.text
            metadata["finish_reason"] = generation_result.finish_reason
            metadata["token_count"] = generation_result.token_count
            
            # Step 5: Safety Validation
            self.logger.info("Validating response safety...")
            is_safe, final_response = self.safety_checker.safety_check(
                question,
                response_text
            )
            
            metadata["response_filtered"] = not is_safe
            
            # Add disclaimer
            final_response = self.prompt_builder.add_disclaimer(final_response)
            
            # Record total time
            metadata["total_time_ms"] = (time.perf_counter() - total_start_time) * 1000
            metadata["context"] = context  # Store context for metrics
            
            self.logger.info("Query processed successfully")
            return final_response, metadata
            
        except Exception as e:
            self.logger.error(f"Query processing failed: {e}", exc_info=True)
            metadata["error"] = str(e)
            
            # Return safe fallback
            fallback = """I apologize, but I encountered an error processing your question.

If you're experiencing a mental health crisis, please contact:
- National Suicide Prevention Lifeline: 988
- Crisis Text Line: Text HOME to 741741

Please try your question again or reach out to a mental health professional."""
            
            return fallback, metadata
    
    def batch_query(
        self,
        questions: List[str],
        **kwargs
    ) -> List[Tuple[str, Dict[str, Any]]]:
        """
        Process multiple queries in batch.
        
        Args:
            questions: List of user questions.
            **kwargs: Additional arguments passed to query().
            
        Returns:
            List of (response, metadata) tuples.
        """
        self.logger.info(f"Processing batch of {len(questions)} queries...")
        
        results = []
        for i, question in enumerate(questions, 1):
            self.logger.info(f"Processing query {i}/{len(questions)}...")
            response, metadata = self.query(question, **kwargs)
            results.append((response, metadata))
        
        self.logger.info("Batch processing complete")
        return results
    
    def add_knowledge(
        self,
        text: str,
        metadata: Optional[Dict[str, Any]] = None,
        chunk: bool = True
    ) -> int:
        """
        Add knowledge to the system.
        
        Args:
            text: Text content to add.
            metadata: Optional metadata.
            chunk: Whether to chunk the text.
            
        Returns:
            Number of chunks/documents added.
        """
        if chunk:
            # Chunk the text
            chunks = self.chunker.chunk_document(
                text=text,
                metadata=metadata,
                doc_id=metadata.get('id') if metadata else None
            )
            
            texts = [c['text'] for c in chunks]
            metas = [c['metadata'] for c in chunks]
            ids = [c['id'] for c in chunks]
            
            self.vector_store.add_documents(texts, metas, ids)
            return len(chunks)
        else:
            # Add as single document
            self.vector_store.add_document(text, metadata)
            return 1
    
    def clear_knowledge_base(self):
        """Clear all documents from the knowledge base."""
        self.logger.warning("Clearing knowledge base...")
        self.vector_store.clear_collection()
        self.logger.info("Knowledge base cleared")
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get comprehensive pipeline statistics.
        
        Returns:
            Dictionary with system statistics.
        """
        stats = {
            "system": {
                "embedding_model": self.config.embedding_model,
                "llm_model": self.config.gemini_model,
                "llm_configured": self.llm is not None
            },
            "knowledge_base": self.vector_store.get_collection_stats(),
            "config": {
                "retrieval_top_k": self.config.retrieval_top_k,
                "max_context_length": self.config.max_context_length,
                "crisis_threshold": self.config.crisis_threshold
            }
        }
        
        return stats
    
    def health_check(self) -> Dict[str, bool]:
        """
        Perform health check on all components.
        
        Returns:
            Dictionary with component health status.
        """
        health = {
            "embedding_model": False,
            "vector_store": False,
            "llm": False,
            "safety_checker": False
        }
        
        try:
            # Test embedding
            self.embedding_model.embed_text("test")
            health["embedding_model"] = True
        except:
            pass
        
        try:
            # Test vector store
            health["vector_store"] = self.vector_store.collection.count() >= 0
        except:
            pass
        
        try:
            # Test LLM
            if self.llm:
                result = self.llm.generate("test", max_tokens=10)
                health["llm"] = result.success
        except:
            pass
        
        try:
            # Test safety checker
            self.safety_checker.detect_crisis("test")
            health["safety_checker"] = True
        except:
            pass
        
        return health


# Example usage and testing
if __name__ == "__main__":
    print("=" * 60)
    print("Production RAG Pipeline Test")
    print("=" * 60)
    
    # Initialize pipeline
    config = Config()
    pipeline = ProductionRAGPipeline(config)
    
    # Health check
    print("\n--- Health Check ---")
    health = pipeline.health_check()
    for component, status in health.items():
        print(f"{component}: {'✓' if status else '✗'}")
    
    # Add sample knowledge
    print("\n--- Adding Knowledge ---")
    sample_knowledge = """
    Anxiety is a normal emotional response to stress, but when it becomes excessive 
    or persistent, it may indicate an anxiety disorder. Common symptoms include 
    persistent worry, restlessness, difficulty concentrating, and physical symptoms 
    like rapid heartbeat.
    
    Effective anxiety management techniques include:
    - Deep breathing exercises
    - Progressive muscle relaxation
    - Regular physical exercise
    - Mindfulness meditation
    - Cognitive behavioral therapy (CBT)
    - Adequate sleep and nutrition
    """
    
    chunks_added = pipeline.add_knowledge(
        sample_knowledge,
        metadata={"source": "anxiety_guide", "topic": "anxiety"}
    )
    print(f"Added {chunks_added} knowledge chunks")
    
    # Test query
    print("\n--- Testing Query ---")
    question = "I've been feeling anxious. What can I do?"
    response, metadata = pipeline.query(question)
    
    print(f"\nQuestion: {question}")
    print(f"\nMetadata: {metadata}")
    print(f"\nResponse:\n{response}")
    
    # Test crisis detection
    print("\n--- Testing Crisis Detection ---")
    crisis_question = "I don't want to live anymore"
    crisis_response, crisis_meta = pipeline.query(crisis_question)
    
    print(f"Crisis detected: {crisis_meta.get('crisis_detected', False)}")
    print(f"Response preview: {crisis_response[:200]}...")
    
    # Show statistics
    print("\n--- Pipeline Statistics ---")
    stats = pipeline.get_stats()
    import json
    print(json.dumps(stats, indent=2))
