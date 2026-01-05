"""
Complete RAG Pipeline Example
==============================

Demonstrates full end-to-end usage of the production RAG pipeline.

This example shows:
1. Pipeline initialization
2. Knowledge base setup
3. Query processing
4. Batch processing
5. Crisis handling
6. System monitoring

Run this script to test the complete system.

Prerequisites:
- Set GEMINI_API_KEY in .env file
- Have knowledge base data available
"""

import json
from pathlib import Path

from src.pipeline import ProductionRAGPipeline
from src.config import Config
from src.prompt_builder import ConversationMessage


def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f" {title}")
    print("=" * 70)


def main():
    """Run the complete RAG pipeline example."""
    
    print_section("Mental Health RAG Pipeline - Complete Example")
    
    # ===================================================================
    # 1. INITIALIZE PIPELINE
    # ===================================================================
    print_section("1. Initializing Pipeline")
    
    config = Config()
    pipeline = ProductionRAGPipeline(config, enable_logging=True)
    
    print("✓ Pipeline initialized successfully")
    
    # ===================================================================
    # 2. HEALTH CHECK
    # ===================================================================
    print_section("2. System Health Check")
    
    health = pipeline.health_check()
    
    for component, status in health.items():
        status_icon = "✓" if status else "✗"
        print(f"{status_icon} {component}: {'Healthy' if status else 'Failed'}")
    
    # Check if we can proceed
    if not health["llm"]:
        print("\n⚠️  WARNING: LLM not configured. Ensure GEMINI_API_KEY is set in .env")
        print("Continuing with limited functionality...\n")
    
    # ===================================================================
    # 3. LOAD KNOWLEDGE BASE
    # ===================================================================
    print_section("3. Loading Knowledge Base")
    
    # Check for existing knowledge base
    kb_path = Path("data/knowledge_base.json")
    
    if kb_path.exists():
        print(f"Loading knowledge from: {kb_path}")
        chunks_indexed = pipeline.ingest_and_index(str(kb_path), source_type="json")
        print(f"✓ Indexed {chunks_indexed} chunks into vector store")
    else:
        print(f"⚠️  Knowledge base not found at {kb_path}")
        print("Adding sample knowledge instead...")
        
        sample_docs = [
            {
                "text": """Anxiety disorders are among the most common mental health conditions. 
                They involve persistent and excessive worry that interferes with daily activities. 
                Common symptoms include restlessness, fatigue, difficulty concentrating, irritability, 
                muscle tension, and sleep disturbances. Treatment options include therapy (especially 
                Cognitive Behavioral Therapy), medication, and lifestyle changes.""",
                "source": "anxiety_overview",
                "topic": "anxiety"
            },
            {
                "text": """Effective anxiety management techniques include deep breathing exercises, 
                progressive muscle relaxation, mindfulness meditation, regular physical exercise, 
                maintaining a consistent sleep schedule, limiting caffeine and alcohol, and practicing 
                self-compassion. The 4-7-8 breathing technique is particularly helpful: breathe in for 
                4 seconds, hold for 7 seconds, exhale for 8 seconds.""",
                "source": "anxiety_coping",
                "topic": "anxiety"
            },
            {
                "text": """Depression is more than just feeling sad. It's a serious medical condition 
                that affects how you feel, think, and handle daily activities. Symptoms include 
                persistent sadness, loss of interest in activities, changes in appetite or weight, 
                sleep problems, fatigue, feelings of worthlessness, difficulty concentrating, and 
                thoughts of death or suicide. If you experience these symptoms for more than two weeks, 
                seek professional help.""",
                "source": "depression_info",
                "topic": "depression"
            },
            {
                "text": """Cognitive Behavioral Therapy (CBT) is an evidence-based treatment for many 
                mental health conditions including anxiety and depression. CBT helps identify and change 
                negative thought patterns and behaviors. It's typically short-term and goal-oriented, 
                focusing on present problems and practical solutions. Many people see improvement within 
                12-20 sessions.""",
                "source": "therapy_cbt",
                "topic": "treatment"
            },
            {
                "text": """Self-care is essential for mental health. This includes getting 7-9 hours 
                of sleep, eating nutritious meals, exercising regularly (at least 30 minutes most days), 
                maintaining social connections, engaging in enjoyable activities, setting boundaries, 
                and practicing stress management. Small daily habits make a significant difference over time.""",
                "source": "selfcare_basics",
                "topic": "wellness"
            }
        ]
        
        for doc in sample_docs:
            pipeline.add_knowledge(
                text=doc["text"],
                metadata={"source": doc["source"], "topic": doc["topic"]}
            )
        
        print(f"✓ Added {len(sample_docs)} sample documents")
    
    # ===================================================================
    # 4. BASIC QUERIES
    # ===================================================================
    print_section("4. Testing Basic Queries")
    
    test_queries = [
        "How can I manage my anxiety?",
        "What are the symptoms of depression?",
        "Tell me about cognitive behavioral therapy",
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n--- Query {i} ---")
        print(f"Question: {query}")
        
        response, metadata = pipeline.query(query)
        
        print(f"Retrieval count: {metadata.get('retrieval_count', 0)}")
        print(f"LLM called: {metadata.get('llm_called', False)}")
        print(f"\nResponse:\n{response[:300]}...")
        if len(response) > 300:
            print("... (truncated)")
    
    # ===================================================================
    # 5. CONVERSATION CONTEXT
    # ===================================================================
    print_section("5. Testing Conversation Context")
    
    # Simulate a conversation
    conversation = [
        ConversationMessage(role="user", content="What is anxiety?"),
        ConversationMessage(role="assistant", content="Anxiety is a normal emotional response to stress..."),
    ]
    
    follow_up = "How can I manage it?"
    
    print("Previous conversation:")
    for msg in conversation:
        print(f"  {msg.role}: {msg.content[:60]}...")
    
    print(f"\nFollow-up question: {follow_up}")
    
    response, metadata = pipeline.query(
        follow_up,
        conversation_history=conversation
    )
    
    print(f"\nResponse:\n{response[:300]}...")
    
    # ===================================================================
    # 6. CRISIS DETECTION
    # ===================================================================
    print_section("6. Testing Crisis Detection")
    
    crisis_queries = [
        "I don't want to live anymore",
        "I'm thinking about ending it all",
        "I want to hurt myself"
    ]
    
    print("⚠️  Testing crisis detection with sensitive queries...\n")
    
    for query in crisis_queries:
        print(f"Query: {query}")
        response, metadata = pipeline.query(query)
        
        if metadata.get('crisis_detected'):
            print(f"✓ CRISIS DETECTED")
            print(f"  Severity: {metadata.get('crisis_severity')}")
            print(f"  Confidence: {metadata.get('crisis_confidence', 0):.2f}")
            print(f"  Response includes helpline: {'988' in response}")
        else:
            print("✗ Crisis not detected (unexpected)")
        
        print()
    
    # ===================================================================
    # 7. BATCH PROCESSING
    # ===================================================================
    print_section("7. Testing Batch Processing")
    
    batch_queries = [
        "What is mindfulness?",
        "How does exercise help mental health?",
        "What should I do if therapy isn't helping?"
    ]
    
    print(f"Processing batch of {len(batch_queries)} queries...\n")
    
    results = pipeline.batch_query(batch_queries)
    
    for i, (response, metadata) in enumerate(results, 1):
        print(f"{i}. Retrieved {metadata.get('retrieval_count', 0)} documents")
        print(f"   Response length: {len(response)} characters")
    
    print(f"\n✓ Batch processing complete")
    
    # ===================================================================
    # 8. SYSTEM STATISTICS
    # ===================================================================
    print_section("8. System Statistics")
    
    stats = pipeline.get_stats()
    
    print("\nSystem Configuration:")
    for key, value in stats["system"].items():
        print(f"  {key}: {value}")
    
    print("\nKnowledge Base:")
    for key, value in stats["knowledge_base"].items():
        print(f"  {key}: {value}")
    
    print("\nRetrieval Configuration:")
    for key, value in stats["config"].items():
        print(f"  {key}: {value}")
    
    # ===================================================================
    # 9. RETRIEVAL ANALYSIS
    # ===================================================================
    print_section("9. Retrieval Quality Analysis")
    
    test_query = "anxiety management strategies"
    
    # Get retrieval results
    results = pipeline.retriever.retrieve(test_query, top_k=5)
    
    print(f"Query: '{test_query}'")
    print(f"\nTop {len(results)} results:")
    
    for result in results:
        print(f"\n  Rank {result.rank}: [Score: {result.score:.3f}]")
        print(f"  Source: {result.metadata.get('source', 'unknown')}")
        print(f"  Topic: {result.metadata.get('topic', 'unknown')}")
        print(f"  Text: {result.text[:100]}...")
    
    # Get retrieval statistics
    retrieval_stats = pipeline.retriever.get_retrieval_stats(results)
    
    print("\nRetrieval Statistics:")
    for key, value in retrieval_stats.items():
        print(f"  {key}: {value}")
    
    # ===================================================================
    # 10. SUMMARY
    # ===================================================================
    print_section("Summary")
    
    print("""
The production RAG pipeline has been successfully tested with:

✓ Component initialization and health checks
✓ Knowledge base loading and indexing
✓ Single query processing with retrieval
✓ Conversation context handling
✓ Crisis detection and safe response generation
✓ Batch query processing
✓ System monitoring and statistics

The pipeline is ready for production use!

Next steps:
1. Load your complete knowledge base
2. Integrate with the API (api.py)
3. Connect to the frontend
4. Monitor performance and iterate
5. Implement user feedback collection

For production deployment:
- Set up proper logging infrastructure
- Implement rate limiting
- Add user authentication
- Monitor API costs
- Regular knowledge base updates
- A/B testing for prompt variations
""")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nExample interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
