"""
Chunking Module
===============

Intelligent text chunking for optimal retrieval performance.
Preserves semantic meaning while maintaining optimal chunk sizes.

This module provides:
1. Sentence-boundary aware chunking
2. Configurable chunk sizes with overlap
3. Metadata preservation
4. Token-count aware splitting

Usage:
    from src.chunking import TextChunker
    
    chunker = TextChunker(chunk_size=300, overlap=50)
    chunks = chunker.chunk_text(long_document)
    
    # With metadata
    chunks_with_meta = chunker.chunk_document(
        text=long_document,
        metadata={"source": "article", "topic": "anxiety"}
    )
"""

import re
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass


@dataclass
class TextChunk:
    """
    A chunk of text with associated metadata.
    
    Attributes:
        text: The chunk text content
        chunk_index: Position in the original document (0-based)
        start_char: Starting character position in original text
        end_char: Ending character position in original text
        metadata: Original document metadata plus chunk-specific info
        token_count: Approximate token count (words * 1.3)
    """
    text: str
    chunk_index: int
    start_char: int
    end_char: int
    metadata: Dict[str, Any]
    token_count: int


class TextChunker:
    """
    Semantic-aware text chunker for RAG systems.
    
    Implements intelligent chunking that:
    - Preserves sentence boundaries
    - Maintains configurable chunk sizes
    - Supports overlap for context preservation
    - Tracks metadata and provenance
    
    Attributes:
        chunk_size: Target chunk size in tokens
        overlap: Number of tokens to overlap between chunks
        min_chunk_size: Minimum acceptable chunk size
    """
    
    # Sentence boundary patterns
    SENTENCE_ENDINGS = r'[.!?]\s+'
    
    def __init__(
        self,
        chunk_size: int = 300,
        overlap: int = 50,
        min_chunk_size: int = 50
    ):
        """
        Initialize the text chunker.
        
        Args:
            chunk_size: Target size of each chunk in tokens.
            overlap: Number of tokens to overlap between chunks.
            min_chunk_size: Minimum chunk size to avoid tiny fragments.
        """
        if chunk_size < min_chunk_size:
            raise ValueError(f"chunk_size must be >= min_chunk_size ({min_chunk_size})")
        
        if overlap >= chunk_size:
            raise ValueError("overlap must be less than chunk_size")
        
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.min_chunk_size = min_chunk_size
    
    def estimate_tokens(self, text: str) -> int:
        """
        Estimate token count for text.
        
        Uses simple heuristic: words * 1.3 (accounting for subword tokens).
        For production, consider using tiktoken or model-specific tokenizer.
        
        Args:
            text: Text to estimate tokens for.
            
        Returns:
            Estimated token count.
        """
        words = len(text.split())
        return int(words * 1.3)
    
    def split_into_sentences(self, text: str) -> List[str]:
        """
        Split text into sentences while preserving meaning.
        
        Args:
            text: Text to split.
            
        Returns:
            List of sentences.
        """
        # Split on sentence endings
        sentences = re.split(self.SENTENCE_ENDINGS, text)
        
        # Filter empty sentences and strip whitespace
        sentences = [s.strip() for s in sentences if s.strip()]
        
        return sentences
    
    def chunk_by_sentences(
        self, 
        text: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[TextChunk]:
        """
        Chunk text by combining sentences up to target chunk size.
        
        This method:
        1. Splits text into sentences
        2. Combines sentences into chunks of ~chunk_size tokens
        3. Adds overlap between chunks
        4. Preserves sentence boundaries (no mid-sentence cuts)
        
        Args:
            text: Text to chunk.
            metadata: Optional metadata to attach to chunks.
            
        Returns:
            List of TextChunk objects.
        """
        if not text or not text.strip():
            return []
        
        sentences = self.split_into_sentences(text)
        chunks = []
        
        current_chunk = []
        current_tokens = 0
        char_position = 0
        
        for sentence in sentences:
            sentence_tokens = self.estimate_tokens(sentence)
            
            # If single sentence exceeds chunk_size, split it further
            if sentence_tokens > self.chunk_size * 1.5:
                # Flush current chunk if exists
                if current_chunk:
                    chunk_text = ' '.join(current_chunk)
                    chunks.append(self._create_chunk(
                        text=chunk_text,
                        index=len(chunks),
                        start_char=char_position,
                        metadata=metadata
                    ))
                    char_position += len(chunk_text)
                    current_chunk = []
                    current_tokens = 0
                
                # Split long sentence by words
                word_chunks = self._split_long_text(sentence)
                for word_chunk in word_chunks:
                    chunks.append(self._create_chunk(
                        text=word_chunk,
                        index=len(chunks),
                        start_char=char_position,
                        metadata=metadata
                    ))
                    char_position += len(word_chunk)
                continue
            
            # Check if adding this sentence exceeds chunk size
            if current_tokens + sentence_tokens > self.chunk_size and current_chunk:
                # Create chunk from accumulated sentences
                chunk_text = ' '.join(current_chunk)
                chunks.append(self._create_chunk(
                    text=chunk_text,
                    index=len(chunks),
                    start_char=char_position,
                    metadata=metadata
                ))
                char_position += len(chunk_text)
                
                # Handle overlap - keep last few sentences
                if self.overlap > 0:
                    overlap_sentences = []
                    overlap_tokens = 0
                    
                    # Add sentences from the end until we reach overlap size
                    for s in reversed(current_chunk):
                        s_tokens = self.estimate_tokens(s)
                        if overlap_tokens + s_tokens <= self.overlap:
                            overlap_sentences.insert(0, s)
                            overlap_tokens += s_tokens
                        else:
                            break
                    
                    current_chunk = overlap_sentences
                    current_tokens = overlap_tokens
                else:
                    current_chunk = []
                    current_tokens = 0
            
            # Add sentence to current chunk
            current_chunk.append(sentence)
            current_tokens += sentence_tokens
        
        # Don't forget the last chunk
        if current_chunk:
            chunk_text = ' '.join(current_chunk)
            if self.estimate_tokens(chunk_text) >= self.min_chunk_size:
                chunks.append(self._create_chunk(
                    text=chunk_text,
                    index=len(chunks),
                    start_char=char_position,
                    metadata=metadata
                ))
        
        return chunks
    
    def _split_long_text(self, text: str) -> List[str]:
        """
        Split text that's too long into smaller pieces by words.
        
        Args:
            text: Long text to split.
            
        Returns:
            List of text chunks.
        """
        words = text.split()
        chunks = []
        current_chunk = []
        current_tokens = 0
        
        for word in words:
            word_tokens = self.estimate_tokens(word)
            
            if current_tokens + word_tokens > self.chunk_size and current_chunk:
                chunks.append(' '.join(current_chunk))
                current_chunk = []
                current_tokens = 0
            
            current_chunk.append(word)
            current_tokens += word_tokens
        
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks
    
    def _create_chunk(
        self,
        text: str,
        index: int,
        start_char: int,
        metadata: Optional[Dict[str, Any]] = None
    ) -> TextChunk:
        """
        Create a TextChunk object with metadata.
        
        Args:
            text: Chunk text.
            index: Chunk index in sequence.
            start_char: Starting character position.
            metadata: Original metadata to include.
            
        Returns:
            TextChunk object.
        """
        chunk_metadata = metadata.copy() if metadata else {}
        chunk_metadata['chunk_index'] = index
        chunk_metadata['chunk_size_tokens'] = self.estimate_tokens(text)
        
        return TextChunk(
            text=text,
            chunk_index=index,
            start_char=start_char,
            end_char=start_char + len(text),
            metadata=chunk_metadata,
            token_count=self.estimate_tokens(text)
        )
    
    def chunk_document(
        self,
        text: str,
        metadata: Optional[Dict[str, Any]] = None,
        doc_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Chunk a document and return in format ready for vector store.
        
        Args:
            text: Document text to chunk.
            metadata: Document metadata.
            doc_id: Optional document ID (will generate chunk IDs from this).
            
        Returns:
            List of dicts with 'text', 'metadata', and 'id' keys.
        """
        chunks = self.chunk_by_sentences(text, metadata)
        
        result = []
        for chunk in chunks:
            chunk_dict = {
                'text': chunk.text,
                'metadata': chunk.metadata,
                'id': f"{doc_id}_chunk_{chunk.chunk_index}" if doc_id else f"chunk_{chunk.chunk_index}"
            }
            result.append(chunk_dict)
        
        return result
    
    def chunk_documents(
        self,
        documents: List[Dict[str, Any]]
    ) -> Tuple[List[str], List[Dict[str, Any]], List[str]]:
        """
        Chunk multiple documents.
        
        Expected document format:
        {
            'text': 'document text',
            'metadata': {'source': '...', 'topic': '...'},
            'id': 'doc_id'
        }
        
        Args:
            documents: List of document dictionaries.
            
        Returns:
            Tuple of (texts, metadatas, ids) ready for vector store.
        """
        all_texts = []
        all_metadatas = []
        all_ids = []
        
        for doc in documents:
            text = doc.get('text', '')
            metadata = doc.get('metadata', {})
            doc_id = doc.get('id', f"doc_{len(all_texts)}")
            
            chunks = self.chunk_document(text, metadata, doc_id)
            
            for chunk in chunks:
                all_texts.append(chunk['text'])
                all_metadatas.append(chunk['metadata'])
                all_ids.append(chunk['id'])
        
        return all_texts, all_metadatas, all_ids
    
    def get_stats(self, chunks: List[TextChunk]) -> Dict[str, Any]:
        """
        Get statistics about a set of chunks.
        
        Args:
            chunks: List of TextChunk objects.
            
        Returns:
            Dictionary with statistics.
        """
        if not chunks:
            return {
                'num_chunks': 0,
                'avg_tokens': 0,
                'min_tokens': 0,
                'max_tokens': 0
            }
        
        token_counts = [chunk.token_count for chunk in chunks]
        
        return {
            'num_chunks': len(chunks),
            'avg_tokens': sum(token_counts) / len(token_counts),
            'min_tokens': min(token_counts),
            'max_tokens': max(token_counts),
            'total_tokens': sum(token_counts)
        }


# Example usage and testing
if __name__ == "__main__":
    print("=" * 60)
    print("Text Chunking Test")
    print("=" * 60)
    
    # Initialize chunker
    chunker = TextChunker(chunk_size=200, overlap=30)
    
    # Sample mental health text
    sample_text = """
    Anxiety disorders are among the most common mental health conditions worldwide. 
    They affect millions of people and can significantly impact daily functioning. 
    Understanding anxiety is the first step toward managing it effectively.
    
    There are several types of anxiety disorders. Generalized anxiety disorder (GAD) 
    involves persistent and excessive worry about various aspects of life. Panic disorder 
    is characterized by sudden episodes of intense fear and physical symptoms. Social 
    anxiety disorder involves intense fear of social situations and being judged by others.
    
    Treatment options for anxiety are diverse and effective. Cognitive-behavioral therapy 
    (CBT) helps identify and change negative thought patterns. Medications like SSRIs can 
    help manage symptoms. Lifestyle changes including regular exercise, adequate sleep, 
    and stress management techniques are also crucial.
    
    Self-care strategies can make a significant difference. Deep breathing exercises help 
    calm the nervous system. Progressive muscle relaxation reduces physical tension. 
    Mindfulness meditation trains the mind to focus on the present moment. Regular physical 
    activity releases endorphins that improve mood.
    
    It's important to seek professional help if anxiety interferes with daily life. Mental 
    health professionals can provide proper diagnosis and treatment. Support groups offer 
    community and shared experiences. Remember that seeking help is a sign of strength, 
    not weakness.
    """
    
    # Test basic chunking
    print("\n--- Basic Chunking ---")
    chunks = chunker.chunk_by_sentences(
        sample_text,
        metadata={"source": "anxiety_guide", "topic": "anxiety"}
    )
    
    print(f"Original text: {chunker.estimate_tokens(sample_text)} tokens")
    print(f"Number of chunks: {len(chunks)}")
    
    for i, chunk in enumerate(chunks, 1):
        print(f"\nChunk {i}:")
        print(f"  Tokens: {chunk.token_count}")
        print(f"  Text: {chunk.text[:100]}...")
        print(f"  Metadata: {chunk.metadata}")
    
    # Test statistics
    print("\n--- Chunk Statistics ---")
    stats = chunker.get_stats(chunks)
    for key, value in stats.items():
        print(f"{key}: {value}")
    
    # Test document chunking (vector store format)
    print("\n--- Document Format Test ---")
    doc_chunks = chunker.chunk_document(
        sample_text,
        metadata={"source": "guide", "topic": "anxiety"},
        doc_id="anxiety_001"
    )
    
    print(f"Generated {len(doc_chunks)} chunks for vector store")
    print(f"Sample chunk ID: {doc_chunks[0]['id']}")
    
    # Test batch processing
    print("\n--- Batch Processing Test ---")
    documents = [
        {
            'text': sample_text,
            'metadata': {'source': 'guide1', 'topic': 'anxiety'},
            'id': 'doc_001'
        },
        {
            'text': "Mindfulness is the practice of being present. It reduces stress and improves well-being.",
            'metadata': {'source': 'guide2', 'topic': 'mindfulness'},
            'id': 'doc_002'
        }
    ]
    
    texts, metadatas, ids = chunker.chunk_documents(documents)
    print(f"Processed {len(documents)} documents into {len(texts)} chunks")
    print(f"Sample IDs: {ids[:3]}")
