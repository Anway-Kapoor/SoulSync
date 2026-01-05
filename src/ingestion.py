"""
Ingestion Module
================

Handles data ingestion from external APIs and sources.
Responsible for fetching mental health content and preparing it for processing.

This module provides:
1. API integration for mental health resources
2. HTML and text cleaning
3. Metadata extraction and normalization
4. Data validation and quality checks

Usage:
    from src.ingestion import MentalHealthDataIngestion
    
    ingestion = MentalHealthDataIngestion()
    
    # Fetch from external APIs
    raw_data = ingestion.fetch_from_api()
    
    # Clean and normalize
    cleaned_data = ingestion.clean_documents(raw_data)
"""

import re
import html
import json
import requests
from typing import List, Dict, Any, Optional
from pathlib import Path
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class Document:
    """
    Structured document for mental health knowledge base.
    
    Attributes:
        text: Cleaned document text
        source: Origin of the document (API, file, etc.)
        topic: Mental health topic category
        url: Optional source URL
        timestamp: When document was ingested
        metadata: Additional metadata
    """
    text: str
    source: str
    topic: str
    url: Optional[str] = None
    timestamp: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage."""
        return asdict(self)


class MentalHealthDataIngestion:
    """
    Data ingestion pipeline for mental health content.
    
    Fetches, validates, and normalizes mental health resources
    from various sources including APIs, files, and web scraping.
    """
    
    # Topic categories for classification
    MENTAL_HEALTH_TOPICS = [
        "anxiety",
        "depression", 
        "stress",
        "self_care",
        "mindfulness",
        "therapy",
        "coping_strategies",
        "crisis",
        "sleep",
        "relationships",
        "general"
    ]
    
    def __init__(self, cache_dir: Optional[str] = None):
        """
        Initialize the ingestion pipeline.
        
        Args:
            cache_dir: Optional directory for caching fetched data.
        """
        self.cache_dir = Path(cache_dir) if cache_dir else None
        if self.cache_dir:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize text content.
        
        Removes:
        - HTML tags and entities
        - Excessive whitespace
        - Special characters and emojis (optional)
        - Metadata noise
        
        Args:
            text: Raw text to clean.
            
        Returns:
            Cleaned and normalized text.
        """
        if not text:
            return ""
        
        # Decode HTML entities
        text = html.unescape(text)
        
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', ' ', text)
        
        # Remove URLs (keep the text, remove the link)
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
        
        # Remove email addresses
        text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '', text)
        
        # Remove excessive punctuation
        text = re.sub(r'([!?.]){2,}', r'\1', text)
        
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove leading/trailing whitespace
        text = text.strip()
        
        return text
    
    def remove_emojis(self, text: str) -> str:
        """
        Remove emojis from text.
        
        Args:
            text: Text potentially containing emojis.
            
        Returns:
            Text with emojis removed.
        """
        # Emoji pattern - covers most common emoji ranges
        emoji_pattern = re.compile(
            "["
            "\U0001F600-\U0001F64F"  # emoticons
            "\U0001F300-\U0001F5FF"  # symbols & pictographs
            "\U0001F680-\U0001F6FF"  # transport & map symbols
            "\U0001F1E0-\U0001F1FF"  # flags (iOS)
            "\U00002702-\U000027B0"
            "\U000024C2-\U0001F251"
            "]+",
            flags=re.UNICODE
        )
        return emoji_pattern.sub(r'', text)
    
    def validate_document(self, doc: Document) -> bool:
        """
        Validate document quality and completeness.
        
        Args:
            doc: Document to validate.
            
        Returns:
            True if document meets quality standards.
        """
        # Check minimum text length
        if len(doc.text) < 50:
            return False
        
        # Check that text is meaningful (not just punctuation/whitespace)
        words = re.findall(r'\b\w+\b', doc.text)
        if len(words) < 10:
            return False
        
        # Check required fields
        if not doc.source or not doc.topic:
            return False
        
        # Check topic is valid
        if doc.topic not in self.MENTAL_HEALTH_TOPICS:
            # Allow unknown topics but log them
            print(f"Warning: Unknown topic '{doc.topic}' for document from {doc.source}")
        
        return True
    
    def fetch_from_healthline_api(self) -> List[Document]:
        """
        Fetch mental health articles from Healthline API (placeholder).
        
        Note: This is a placeholder. In production, you would:
        1. Register for API access
        2. Implement proper authentication
        3. Handle rate limiting
        4. Implement caching
        
        Returns:
            List of Document objects.
        """
        # Placeholder implementation
        # In production, replace with actual API calls
        print("Note: Using placeholder data. Implement actual API integration.")
        
        placeholder_data = [
            {
                "title": "Understanding Anxiety Disorders",
                "content": "Anxiety disorders are the most common mental health condition. They involve persistent worry and fear that interferes with daily activities. Common types include generalized anxiety disorder (GAD), panic disorder, and social anxiety disorder. Treatment options include therapy, medication, and lifestyle changes.",
                "topic": "anxiety",
                "url": "https://www.healthline.com/health/anxiety"
            },
            {
                "title": "Recognizing Depression Symptoms", 
                "content": "Depression is more than just feeling sad. It's a serious medical condition that affects your thoughts, feelings, and behaviors. Key symptoms include persistent sadness, loss of interest in activities, changes in sleep and appetite, fatigue, and difficulty concentrating. If you experience these symptoms for more than two weeks, consult a healthcare provider.",
                "topic": "depression",
                "url": "https://www.healthline.com/health/depression"
            }
        ]
        
        documents = []
        for item in placeholder_data:
            doc = Document(
                text=self.clean_text(item["content"]),
                source="healthline_api",
                topic=item["topic"],
                url=item.get("url"),
                timestamp=datetime.now().isoformat(),
                metadata={"title": item.get("title")}
            )
            documents.append(doc)
        
        return documents
    
    def fetch_from_nimh(self) -> List[Document]:
        """
        Fetch content from NIMH (National Institute of Mental Health).
        
        Note: Placeholder implementation. In production:
        1. Use official NIMH APIs or web scraping (with permission)
        2. Respect robots.txt and rate limits
        3. Cache responses
        
        Returns:
            List of Document objects.
        """
        print("Note: Using placeholder NIMH data.")
        
        placeholder_data = [
            {
                "title": "What is Mental Health?",
                "content": "Mental health includes our emotional, psychological, and social well-being. It affects how we think, feel, and act. It also helps determine how we handle stress, relate to others, and make choices. Mental health is important at every stage of life, from childhood and adolescence through adulthood.",
                "topic": "general"
            }
        ]
        
        documents = []
        for item in placeholder_data:
            doc = Document(
                text=self.clean_text(item["content"]),
                source="nimh",
                topic=item["topic"],
                timestamp=datetime.now().isoformat(),
                metadata={"title": item.get("title")}
            )
            documents.append(doc)
        
        return documents
    
    def load_from_json(self, json_path: str) -> List[Document]:
        """
        Load documents from a JSON file.
        
        Expected format:
        [
            {
                "text": "document text",
                "source": "source name",
                "topic": "topic category",
                "url": "optional url",
                "metadata": {}
            }
        ]
        
        Args:
            json_path: Path to JSON file.
            
        Returns:
            List of Document objects.
        """
        path = Path(json_path)
        if not path.exists():
            raise FileNotFoundError(f"JSON file not found: {json_path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        documents = []
        for item in data:
            doc = Document(
                text=self.clean_text(item.get("text", "")),
                source=item.get("source", "unknown"),
                topic=item.get("topic", "general"),
                url=item.get("url"),
                timestamp=datetime.now().isoformat(),
                metadata=item.get("metadata")
            )
            
            if self.validate_document(doc):
                documents.append(doc)
            else:
                print(f"Warning: Skipping invalid document from {doc.source}")
        
        print(f"Loaded {len(documents)} valid documents from {json_path}")
        return documents
    
    def load_from_text_file(
        self, 
        file_path: str,
        source: str = "text_file",
        topic: str = "general"
    ) -> Document:
        """
        Load content from a plain text file.
        
        Args:
            file_path: Path to text file.
            source: Source identifier for the document.
            topic: Topic category.
            
        Returns:
            Document object.
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Text file not found: {file_path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            text = f.read()
        
        doc = Document(
            text=self.clean_text(text),
            source=source,
            topic=topic,
            timestamp=datetime.now().isoformat(),
            metadata={"filename": path.name}
        )
        
        return doc
    
    def fetch_all(self) -> List[Document]:
        """
        Fetch documents from all configured sources.
        
        Returns:
            Combined list of all fetched documents.
        """
        all_documents = []
        
        print("Fetching documents from all sources...")
        
        # Fetch from APIs
        try:
            healthline_docs = self.fetch_from_healthline_api()
            all_documents.extend(healthline_docs)
            print(f"Fetched {len(healthline_docs)} documents from Healthline")
        except Exception as e:
            print(f"Error fetching from Healthline: {e}")
        
        try:
            nimh_docs = self.fetch_from_nimh()
            all_documents.extend(nimh_docs)
            print(f"Fetched {len(nimh_docs)} documents from NIMH")
        except Exception as e:
            print(f"Error fetching from NIMH: {e}")
        
        # Validate all documents
        valid_documents = [doc for doc in all_documents if self.validate_document(doc)]
        
        print(f"\nTotal documents fetched: {len(all_documents)}")
        print(f"Valid documents: {len(valid_documents)}")
        
        return valid_documents
    
    def save_cache(self, documents: List[Document], filename: str = "cache.json"):
        """
        Save documents to cache file.
        
        Args:
            documents: List of documents to cache.
            filename: Cache filename.
        """
        if not self.cache_dir:
            print("No cache directory configured")
            return
        
        cache_file = self.cache_dir / filename
        
        data = [doc.to_dict() for doc in documents]
        
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"Cached {len(documents)} documents to {cache_file}")
    
    def load_cache(self, filename: str = "cache.json") -> List[Document]:
        """
        Load documents from cache file.
        
        Args:
            filename: Cache filename.
            
        Returns:
            List of cached documents.
        """
        if not self.cache_dir:
            raise ValueError("No cache directory configured")
        
        cache_file = self.cache_dir / filename
        
        if not cache_file.exists():
            return []
        
        with open(cache_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        documents = [Document(**item) for item in data]
        print(f"Loaded {len(documents)} documents from cache")
        
        return documents


# Example usage and testing
if __name__ == "__main__":
    print("=" * 60)
    print("Mental Health Data Ingestion Test")
    print("=" * 60)
    
    # Initialize ingestion pipeline
    ingestion = MentalHealthDataIngestion(cache_dir="data/cache")
    
    # Test text cleaning
    print("\n--- Text Cleaning Test ---")
    dirty_text = """
        <h1>Managing Anxiety</h1>
        <p>Anxiety can be overwhelming!!! 😰 But there are strategies...
        Visit https://example.com for more info.</p>
        Contact us at support@example.com
    """
    clean_text = ingestion.clean_text(dirty_text)
    print(f"Original: {dirty_text[:100]}...")
    print(f"Cleaned: {clean_text}")
    
    # Test document fetching
    print("\n--- Fetching Documents ---")
    documents = ingestion.fetch_all()
    
    for i, doc in enumerate(documents[:3], 1):
        print(f"\n{i}. [{doc.topic}] from {doc.source}")
        print(f"   Text: {doc.text[:100]}...")
        print(f"   Valid: {ingestion.validate_document(doc)}")
    
    # Test caching
    print("\n--- Caching Test ---")
    ingestion.save_cache(documents, "test_cache.json")
    loaded_docs = ingestion.load_cache("test_cache.json")
    print(f"Cached and loaded {len(loaded_docs)} documents")
