"""
Ingestion Module
================

Handles data ingestion from external APIs and sources.
Responsible for fetching mental health content and preparing it for processing.

This module provides:
1. API integration for mental health resources (PubMed E-utilities)
2. HTML and text cleaning
3. Metadata extraction and normalization
4. Data validation and quality checks

Usage:
    from src.ingestion import MentalHealthDataIngestion
    
    ingestion = MentalHealthDataIngestion()
    
    # Fetch from external APIs
    raw_data = ingestion.fetch_all()
    
    # Clean and normalize
    cleaned_data = [doc for doc in raw_data if ingestion.validate_document(doc)]
"""

import re
import html
import json
import time
import requests
import xml.etree.ElementTree as ET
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
    from PubMed E-utilities (NCBI), local files, and other sources.
    """
    
    # PubMed E-utilities base URL
    PUBMED_BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
    
    # Rate limit delay (seconds) — free tier allows 3 req/sec
    RATE_LIMIT_DELAY = 0.4
    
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
    
    # PubMed search queries mapped to topics
    PUBMED_TOPIC_QUERIES = {
        "anxiety": "anxiety disorders treatment self-help",
        "depression": "depression coping strategies self-help",
        "stress": "stress management techniques mindfulness",
        "mindfulness": "mindfulness meditation mental health benefits",
        "therapy": "cognitive behavioral therapy techniques",
        "sleep": "sleep hygiene mental health",
        "crisis": "mental health crisis intervention support",
        "self_care": "self care mental wellness strategies",
    }
    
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
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
        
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
    
    # ----------------------------------------------------------------
    # PubMed E-utilities API Integration
    # ----------------------------------------------------------------
    
    def _pubmed_search(self, query: str, max_results: int = 5) -> List[str]:
        """
        Search PubMed for article IDs matching a query (ESearch).
        
        Args:
            query: Search query string.
            max_results: Maximum number of results to return.
            
        Returns:
            List of PubMed article IDs (PMIDs).
        """
        url = f"{self.PUBMED_BASE_URL}/esearch.fcgi"
        params = {
            "db": "pubmed",
            "term": query,
            "retmax": max_results,
            "retmode": "json",
            "sort": "relevance",
        }
        
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        
        data = response.json()
        pmids = data.get("esearchresult", {}).get("idlist", [])
        
        return pmids
    
    def _pubmed_fetch(self, pmids: List[str]) -> List[Dict[str, Any]]:
        """
        Fetch article details from PubMed by IDs (EFetch).
        
        Parses the XML response to extract title, abstract, journal,
        keywords, and DOI for each article.
        
        Args:
            pmids: List of PubMed article IDs.
            
        Returns:
            List of article dicts with keys: title, abstract, journal,
            keywords, doi, pmid, url.
        """
        if not pmids:
            return []
        
        url = f"{self.PUBMED_BASE_URL}/efetch.fcgi"
        params = {
            "db": "pubmed",
            "id": ",".join(pmids),
            "retmode": "xml",
            "rettype": "abstract",
        }
        
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        
        return self._parse_pubmed_xml(response.text)
    
    def _parse_pubmed_xml(self, xml_text: str) -> List[Dict[str, Any]]:
        """
        Parse PubMed EFetch XML response into article dicts.
        
        Args:
            xml_text: Raw XML string from EFetch.
            
        Returns:
            List of parsed article dicts.
        """
        articles = []
        
        try:
            root = ET.fromstring(xml_text)
        except ET.ParseError as e:
            print(f"Error parsing PubMed XML: {e}")
            return []
        
        for article_elem in root.findall(".//PubmedArticle"):
            try:
                article = self._parse_single_article(article_elem)
                if article:
                    articles.append(article)
            except Exception as e:
                print(f"Error parsing article: {e}")
                continue
        
        return articles
    
    def _parse_single_article(self, article_elem) -> Optional[Dict[str, Any]]:
        """
        Parse a single <PubmedArticle> XML element.
        
        Args:
            article_elem: XML element for one PubMed article.
            
        Returns:
            Dict with article fields, or None if abstract is missing.
        """
        citation = article_elem.find(".//MedlineCitation")
        if citation is None:
            return None
        
        # PMID
        pmid_elem = citation.find("PMID")
        pmid = pmid_elem.text if pmid_elem is not None else ""
        
        # Title
        title_elem = citation.find(".//ArticleTitle")
        title = title_elem.text if title_elem is not None else ""
        
        # Abstract — may have multiple <AbstractText> sections
        abstract_parts = []
        for abstract_text in citation.findall(".//Abstract/AbstractText"):
            label = abstract_text.get("Label", "")
            # Get all text including tail from child elements
            text = "".join(abstract_text.itertext()).strip()
            if label and text:
                abstract_parts.append(f"{label}: {text}")
            elif text:
                abstract_parts.append(text)
        
        abstract = " ".join(abstract_parts)
        
        if not abstract:
            return None  # Skip articles without abstracts
        
        # Journal
        journal_elem = citation.find(".//Journal/Title")
        journal = journal_elem.text if journal_elem is not None else ""
        
        # Keywords
        keywords = []
        for kw in citation.findall(".//KeywordList/Keyword"):
            if kw.text:
                keywords.append(kw.text)
        
        # DOI
        doi = ""
        for article_id in article_elem.findall(".//ArticleIdList/ArticleId"):
            if article_id.get("IdType") == "doi":
                doi = article_id.text or ""
                break
        
        return {
            "pmid": pmid,
            "title": title,
            "abstract": abstract,
            "journal": journal,
            "keywords": keywords,
            "doi": doi,
            "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else None,
        }
    
    def fetch_from_pubmed(
        self,
        topic: str,
        query: str,
        max_results: int = 5
    ) -> List[Document]:
        """
        Fetch mental health articles from PubMed for a given topic.
        
        Uses the NCBI E-utilities API (free, no auth required):
          1. ESearch to find article IDs matching the query
          2. EFetch to retrieve full abstracts + metadata
        
        Args:
            topic: Mental health topic category.
            query: PubMed search query string.
            max_results: Max articles to fetch per topic.
            
        Returns:
            List of Document objects with real article content.
        """
        print(f"  Searching PubMed for '{topic}': {query}")
        
        # Step 1: Search for article IDs
        pmids = self._pubmed_search(query, max_results)
        
        if not pmids:
            print(f"  No results found for topic '{topic}'")
            return []
        
        # Rate limit
        time.sleep(self.RATE_LIMIT_DELAY)
        
        # Step 2: Fetch full article details
        articles = self._pubmed_fetch(pmids)
        
        # Step 3: Convert to Document objects
        documents = []
        for article in articles:
            # Combine title + abstract for richer content
            full_text = f"{article['title']}. {article['abstract']}"
            
            doc = Document(
                text=self.clean_text(full_text),
                source=f"pubmed:{article.get('journal', 'unknown')}",
                topic=topic,
                url=article.get("url"),
                timestamp=datetime.now().isoformat(),
                metadata={
                    "title": article.get("title"),
                    "pmid": article.get("pmid"),
                    "doi": article.get("doi"),
                    "journal": article.get("journal"),
                    "keywords": article.get("keywords", []),
                }
            )
            documents.append(doc)
        
        print(f"  Fetched {len(documents)} articles for '{topic}'")
        return documents
    
    def fetch_from_pubmed_nimh(self, max_results: int = 5) -> List[Document]:
        """
        Fetch NIMH-affiliated articles from PubMed.
        
        Filters by NIMH affiliation to get articles specifically from
        the National Institute of Mental Health.
        
        Args:
            max_results: Max articles to fetch.
        
        Returns:
            List of Document objects.
        """
        query = "nimh[affiliation] mental health treatment review"
        return self.fetch_from_pubmed(
            topic="general",
            query=query,
            max_results=max_results
        )
    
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
        Fetch documents from all configured PubMed topic queries.
        
        Iterates through PUBMED_TOPIC_QUERIES, fetches articles for
        each topic, and combines all results. Includes rate limiting
        between requests.
        
        Returns:
            Combined list of all fetched and validated documents.
        """
        all_documents = []
        
        print("Fetching documents from PubMed E-utilities API...")
        print(f"Topics to fetch: {list(self.PUBMED_TOPIC_QUERIES.keys())}\n")
        
        # Fetch from PubMed for each topic
        for topic, query in self.PUBMED_TOPIC_QUERIES.items():
            try:
                docs = self.fetch_from_pubmed(topic=topic, query=query, max_results=5)
                all_documents.extend(docs)
            except requests.RequestException as e:
                print(f"  Error fetching '{topic}' from PubMed: {e}")
            except Exception as e:
                print(f"  Unexpected error for '{topic}': {e}")
            
            # Rate limit between topics
            time.sleep(self.RATE_LIMIT_DELAY)
        
        # Fetch NIMH-specific articles
        try:
            print("\n  Fetching NIMH-affiliated articles...")
            nimh_docs = self.fetch_from_pubmed_nimh(max_results=5)
            all_documents.extend(nimh_docs)
        except requests.RequestException as e:
            print(f"  Error fetching NIMH articles: {e}")
        except Exception as e:
            print(f"  Unexpected error for NIMH: {e}")
        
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
    
    # Test document fetching from PubMed
    print("\n--- Fetching Documents from PubMed ---")
    documents = ingestion.fetch_all()
    
    for i, doc in enumerate(documents[:5], 1):
        print(f"\n{i}. [{doc.topic}] from {doc.source}")
        print(f"   Title: {doc.metadata.get('title', 'N/A')[:80]}")
        print(f"   Text: {doc.text[:120]}...")
        print(f"   URL: {doc.url}")
        print(f"   Valid: {ingestion.validate_document(doc)}")
    
    # Test caching
    print("\n--- Caching Test ---")
    ingestion.save_cache(documents, "test_cache.json")
    loaded_docs = ingestion.load_cache("test_cache.json")
    print(f"Cached and loaded {len(loaded_docs)} documents")
