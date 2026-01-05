"""
Data Ingestion and Indexing Example
====================================

Demonstrates how to ingest mental health content from various sources
and index it into the vector database for retrieval.

This example shows:
1. Loading data from JSON files
2. Fetching from external APIs (placeholder)
3. Processing and chunking text
4. Indexing into ChromaDB
5. Verifying indexed content

Usage:
    python examples/ingestion_example.py
"""

from pathlib import Path
import json

from src.ingestion import MentalHealthDataIngestion, Document
from src.chunking import TextChunker
from src.embeddings import EmbeddingModel
from src.vector_store import VectorStore


def print_section(title: str):
    """Print formatted section header."""
    print("\n" + "=" * 60)
    print(f" {title}")
    print("=" * 60)


def main():
    print_section("Mental Health Data Ingestion & Indexing")
    
    # ===================================================================
    # 1. INITIALIZE COMPONENTS
    # ===================================================================
    print_section("1. Initializing Components")
    
    # Initialize ingestion
    ingestion = MentalHealthDataIngestion(cache_dir="data/cache")
    print("✓ Data ingestion initialized")
    
    # Initialize chunker
    chunker = TextChunker(chunk_size=300, overlap=50)
    print("✓ Text chunker initialized")
    
    # Initialize embedding model
    embedder = EmbeddingModel()
    print("✓ Embedding model loaded")
    
    # Initialize vector store
    store = VectorStore(
        embedding_model=embedder,
        persist_directory="data/chroma_db"
    )
    print("✓ Vector store initialized")
    
    # ===================================================================
    # 2. DATA CLEANING DEMONSTRATION
    # ===================================================================
    print_section("2. Text Cleaning Demonstration")
    
    dirty_text = """
    <h1>Understanding Anxiety</h1>
    <p>Anxiety can be <b>overwhelming</b>!!! 😰😨😱</p>
    <p>Visit https://example.com/anxiety for more info.</p>
    <p>Email us: support@mentalhealth.com</p>
    <div>Multiple    spaces    and
    
    newlines</div>
    """
    
    print("\nOriginal text:")
    print(dirty_text[:200])
    
    cleaned = ingestion.clean_text(dirty_text)
    print("\nCleaned text:")
    print(cleaned)
    
    # ===================================================================
    # 3. LOAD FROM JSON
    # ===================================================================
    print_section("3. Loading from JSON File")
    
    kb_path = Path("data/knowledge_base.json")
    
    if kb_path.exists():
        print(f"Loading from: {kb_path}")
        documents = ingestion.load_from_json(str(kb_path))
        print(f"✓ Loaded {len(documents)} documents")
        
        # Show sample
        if documents:
            sample = documents[0]
            print(f"\nSample document:")
            print(f"  Source: {sample.source}")
            print(f"  Topic: {sample.topic}")
            print(f"  Text: {sample.text[:100]}...")
    else:
        print(f"⚠️  File not found: {kb_path}")
        print("Creating sample documents instead...")
        
        # Create sample documents
        documents = [
            Document(
                text=ingestion.clean_text("""
                    Anxiety is a normal response to stress, but when it becomes excessive,
                    it may be an anxiety disorder. Common symptoms include persistent worry,
                    restlessness, fatigue, and difficulty concentrating.
                """),
                source="sample_guide",
                topic="anxiety"
            ),
            Document(
                text=ingestion.clean_text("""
                    Depression affects how you feel, think, and handle daily activities.
                    Symptoms include persistent sadness, loss of interest, changes in appetite
                    or sleep, and difficulty concentrating. Professional help is important.
                """),
                source="sample_guide",
                topic="depression"
            ),
            Document(
                text=ingestion.clean_text("""
                    Self-care practices are essential for mental wellness. This includes
                    adequate sleep (7-9 hours), regular exercise, healthy eating, social
                    connections, and stress management techniques like meditation.
                """),
                source="sample_guide",
                topic="wellness"
            )
        ]
        
        print(f"✓ Created {len(documents)} sample documents")
    
    # ===================================================================
    # 4. DOCUMENT VALIDATION
    # ===================================================================
    print_section("4. Document Validation")
    
    valid_docs = []
    for i, doc in enumerate(documents):
        is_valid = ingestion.validate_document(doc)
        if is_valid:
            valid_docs.append(doc)
            print(f"✓ Document {i+1}: Valid")
        else:
            print(f"✗ Document {i+1}: Invalid (skipped)")
    
    print(f"\nValid documents: {len(valid_docs)}/{len(documents)}")
    
    # ===================================================================
    # 5. TEXT CHUNKING
    # ===================================================================
    print_section("5. Chunking Documents")
    
    all_chunks = []
    
    for doc in valid_docs:
        chunks = chunker.chunk_by_sentences(
            text=doc.text,
            metadata={
                "source": doc.source,
                "topic": doc.topic
            }
        )
        all_chunks.extend(chunks)
    
    print(f"✓ Created {len(all_chunks)} chunks from {len(valid_docs)} documents")
    
    # Show chunk statistics
    stats = chunker.get_stats(all_chunks)
    print(f"\nChunk Statistics:")
    print(f"  Total chunks: {stats['num_chunks']}")
    print(f"  Avg tokens: {stats['avg_tokens']:.1f}")
    print(f"  Min tokens: {stats['min_tokens']}")
    print(f"  Max tokens: {stats['max_tokens']}")
    
    # Show sample chunk
    if all_chunks:
        sample_chunk = all_chunks[0]
        print(f"\nSample chunk:")
        print(f"  Index: {sample_chunk.chunk_index}")
        print(f"  Tokens: {sample_chunk.token_count}")
        print(f"  Text: {sample_chunk.text[:100]}...")
    
    # ===================================================================
    # 6. INDEXING INTO VECTOR STORE
    # ===================================================================
    print_section("6. Indexing into Vector Store")
    
    # Clear existing data (optional)
    print("Clearing existing data...")
    store.clear_collection()
    
    # Prepare data for indexing
    texts = [chunk.text for chunk in all_chunks]
    metadatas = [chunk.metadata for chunk in all_chunks]
    ids = [f"chunk_{i}" for i in range(len(all_chunks))]
    
    # Index
    print(f"Indexing {len(texts)} chunks...")
    store.add_documents(texts, metadatas, ids)
    
    print(f"✓ Successfully indexed {len(texts)} chunks")
    
    # ===================================================================
    # 7. VERIFY INDEXING
    # ===================================================================
    print_section("7. Verifying Indexed Content")
    
    # Get collection stats
    stats = store.get_collection_stats()
    print(f"\nVector Store Statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    # Test retrieval
    test_query = "How can I manage anxiety?"
    print(f"\nTest query: '{test_query}'")
    
    results = store.retrieve(test_query, top_k=3)
    
    print(f"\nTop {len(results)} results:")
    for i, result in enumerate(results, 1):
        print(f"\n  {i}. [Score: {result['relevance_score']:.3f}]")
        print(f"     Source: {result['metadata'].get('source', 'unknown')}")
        print(f"     Topic: {result['metadata'].get('topic', 'unknown')}")
        print(f"     Text: {result['document'][:80]}...")
    
    # ===================================================================
    # 8. CACHING
    # ===================================================================
    print_section("8. Caching Documents")
    
    # Save to cache
    cache_file = "processed_documents.json"
    print(f"Saving to cache: {cache_file}")
    
    ingestion.save_cache(valid_docs, filename=cache_file)
    print("✓ Documents cached")
    
    # Load from cache
    print(f"\nLoading from cache...")
    cached_docs = ingestion.load_cache(filename=cache_file)
    print(f"✓ Loaded {len(cached_docs)} documents from cache")
    
    # ===================================================================
    # 9. TOPIC DISTRIBUTION
    # ===================================================================
    print_section("9. Knowledge Base Analysis")
    
    # Analyze topic distribution
    topic_counts = {}
    for doc in valid_docs:
        topic = doc.topic
        topic_counts[topic] = topic_counts.get(topic, 0) + 1
    
    print("\nTopic Distribution:")
    for topic, count in sorted(topic_counts.items()):
        print(f"  {topic}: {count} documents")
    
    # Analyze chunk distribution by topic
    chunk_topic_counts = {}
    for chunk in all_chunks:
        topic = chunk.metadata.get('topic', 'unknown')
        chunk_topic_counts[topic] = chunk_topic_counts.get(topic, 0) + 1
    
    print("\nChunk Distribution by Topic:")
    for topic, count in sorted(chunk_topic_counts.items()):
        print(f"  {topic}: {count} chunks")
    
    # ===================================================================
    # SUMMARY
    # ===================================================================
    print_section("Summary")
    
    print(f"""
Ingestion and indexing complete!

Documents processed: {len(valid_docs)}
Chunks created: {len(all_chunks)}
Chunks indexed: {store.collection.count()}

The knowledge base is now ready for retrieval.

Next steps:
1. Add more diverse content
2. Implement automated data refresh
3. Monitor retrieval quality
4. Update embeddings as needed
5. Expand to additional mental health topics
""")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
