"""
Setup and Verification Script
==============================

Automated setup and verification for the Mental Health RAG Pipeline.

This script:
1. Checks Python version
2. Verifies dependencies
3. Validates configuration
4. Tests components
5. Initializes knowledge base
6. Runs health checks

Usage:
    python setup.py
"""

import sys
import subprocess
from pathlib import Path


def print_header(title: str):
    """Print formatted header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_status(message: str, status: bool):
    """Print status message with icon."""
    icon = "✓" if status else "✗"
    print(f"{icon} {message}")


def check_python_version():
    """Check Python version is >= 3.8."""
    print_header("1. Checking Python Version")
    
    version = sys.version_info
    required = (3, 8)
    
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version >= required:
        print_status(f"Python {version.major}.{version.minor} is compatible", True)
        return True
    else:
        print_status(f"Python >= {required[0]}.{required[1]} required", False)
        return False


def check_dependencies():
    """Check if all required packages are installed."""
    print_header("2. Checking Dependencies")
    
    required_packages = [
        "google.generativeai",
        "sentence_transformers",
        "chromadb",
        "dotenv",
        "numpy",
        "fastapi",
        "uvicorn",
        "pydantic"
    ]
    
    missing = []
    
    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
            print_status(f"{package}", True)
        except ImportError:
            print_status(f"{package}", False)
            missing.append(package)
    
    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        print("\nInstall with:")
        print("  pip install -r requirements.txt")
        return False
    
    return True


def check_env_file():
    """Check if .env file exists and has required keys."""
    print_header("3. Checking Configuration")
    
    env_file = Path(".env")
    
    if not env_file.exists():
        print_status(".env file exists", False)
        print("\n⚠️  Create a .env file with:")
        print("  GEMINI_API_KEY=your_api_key_here")
        return False
    
    print_status(".env file exists", True)
    
    # Check for API key
    with open(env_file) as f:
        content = f.read()
    
    if "GEMINI_API_KEY" in content:
        # Check if it's set (not the placeholder)
        if "your_gemini_api_key_here" not in content and "=" in content:
            print_status("GEMINI_API_KEY is set", True)
            return True
        else:
            print_status("GEMINI_API_KEY needs to be configured", False)
            print("\n⚠️  Update .env with your actual API key")
            print("  Get one at: https://makersuite.google.com/app/apikey")
            return False
    else:
        print_status("GEMINI_API_KEY not found in .env", False)
        return False


def test_imports():
    """Test importing core modules."""
    print_header("4. Testing Module Imports")
    
    modules = [
        ("src.config", "Config"),
        ("src.embeddings", "EmbeddingModel"),
        ("src.vector_store", "VectorStore"),
        ("src.retriever", "Retriever"),
        ("src.prompt_builder", "PromptBuilder"),
        ("src.llm_gemini", "GeminiLLM"),
        ("src.safety", "SafetyChecker"),
        ("src.chunking", "TextChunker"),
        ("src.ingestion", "MentalHealthDataIngestion"),
        ("src.pipeline", "ProductionRAGPipeline")
    ]
    
    all_success = True
    
    for module_name, class_name in modules:
        try:
            module = __import__(module_name, fromlist=[class_name])
            getattr(module, class_name)
            print_status(f"{module_name}.{class_name}", True)
        except Exception as e:
            print_status(f"{module_name}.{class_name}: {e}", False)
            all_success = False
    
    return all_success


def test_components():
    """Test basic functionality of components."""
    print_header("5. Testing Components")
    
    try:
        # Test config
        from src.config import Config
        config = Config()
        print_status("Configuration loaded", True)
        
        # Test embeddings (will download model if needed)
        print("\n  Loading embedding model (may take a moment)...")
        from src.embeddings import EmbeddingModel
        embedder = EmbeddingModel()
        test_embedding = embedder.embed_text("test")
        print_status(f"Embeddings working (dim={len(test_embedding)})", True)
        
        # Test chunking
        from src.chunking import TextChunker
        chunker = TextChunker()
        chunks = chunker.chunk_by_sentences("This is a test. Another sentence.")
        print_status(f"Chunking working ({len(chunks)} chunks)", True)
        
        # Test vector store
        from src.vector_store import VectorStore
        store = VectorStore(embedder, collection_name="test_setup")
        store.clear_collection()
        store.add_document("test document", {"source": "test"})
        print_status(f"Vector store working ({store.collection.count()} docs)", True)
        
        # Test safety
        from src.safety import SafetyChecker
        checker = SafetyChecker(config)
        result = checker.detect_crisis("I'm feeling sad")
        print_status(f"Safety checker working", True)
        
        # Test LLM (if configured)
        try:
            from src.llm_gemini import GeminiLLM
            llm = GeminiLLM(config)
            print_status("LLM configured", True)
        except Exception as e:
            print_status(f"LLM not configured: {str(e)[:50]}", False)
        
        return True
        
    except Exception as e:
        print_status(f"Component test failed: {e}", False)
        return False


def setup_directories():
    """Create necessary directories."""
    print_header("6. Setting Up Directories")
    
    directories = [
        "data",
        "data/chroma_db",
        "data/cache",
        "logs"
    ]
    
    for dir_path in directories:
        path = Path(dir_path)
        path.mkdir(parents=True, exist_ok=True)
        print_status(f"Directory: {dir_path}", True)
    
    return True


def check_knowledge_base():
    """Check if knowledge base exists."""
    print_header("7. Checking Knowledge Base")
    
    kb_path = Path("data/knowledge_base.json")
    
    if kb_path.exists():
        print_status(f"Knowledge base found: {kb_path}", True)
        
        # Count entries
        import json
        with open(kb_path) as f:
            data = json.load(f)
        
        print(f"  Contains {len(data)} documents")
        return True
    else:
        print_status("Knowledge base not found (will use sample data)", False)
        print("\n  To add your knowledge base:")
        print("  1. Create data/knowledge_base.json")
        print("  2. Format: [{\"id\": \"...\", \"text\": \"...\", \"source\": \"...\", \"topic\": \"...\"}]")
        return False


def run_health_check():
    """Run pipeline health check if possible."""
    print_header("8. Running Health Check")
    
    try:
        from src.pipeline import ProductionRAGPipeline
        from src.config import Config
        
        config = Config()
        pipeline = ProductionRAGPipeline(config, enable_logging=False)
        
        health = pipeline.health_check()
        
        for component, status in health.items():
            print_status(component, status)
        
        # Check if critical components are healthy
        critical = ["embedding_model", "vector_store", "safety_checker"]
        all_critical_ok = all(health.get(comp, False) for comp in critical)
        
        return all_critical_ok
        
    except Exception as e:
        print_status(f"Health check failed: {e}", False)
        return False


def print_next_steps(all_checks_passed: bool):
    """Print next steps based on setup results."""
    print_header("Next Steps")
    
    if all_checks_passed:
        print("""
✅ Setup complete! Your RAG pipeline is ready.

Quick Start:
  1. Run the complete example:
     python examples/complete_pipeline_example.py
  
  2. Start the API server:
     python api.py
  
  3. Start the frontend (in another terminal):
     cd frontend
     npm install
     npm run dev

Documentation:
  - See PIPELINE_README.md for detailed documentation
  - Check examples/ for usage examples

Support:
  - Review logs in rag_pipeline.log
  - Check data/chroma_db/ for vector store data
""")
    else:
        print("""
⚠️  Some checks failed. Please address the issues above.

Common fixes:
  1. Install dependencies:
     pip install -r requirements.txt
  
  2. Configure API key in .env:
     GEMINI_API_KEY=your_key_here
  
  3. Check Python version (>= 3.8 required)

After fixing, run this setup script again:
  python setup.py
""")


def main():
    """Run complete setup and verification."""
    print_header("Mental Health RAG Pipeline - Setup & Verification")
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Configuration", check_env_file),
        ("Module Imports", test_imports),
        ("Component Tests", test_components),
        ("Directories", setup_directories),
        ("Knowledge Base", check_knowledge_base),
        ("Health Check", run_health_check)
    ]
    
    results = {}
    
    for check_name, check_func in checks:
        try:
            results[check_name] = check_func()
        except Exception as e:
            print(f"\n❌ Error during {check_name}: {e}")
            results[check_name] = False
    
    # Summary
    print_header("Setup Summary")
    
    passed = sum(results.values())
    total = len(results)
    
    for check_name, result in results.items():
        print_status(check_name, result)
    
    print(f"\n{passed}/{total} checks passed")
    
    # Determine if critical checks passed
    critical_checks = ["Python Version", "Dependencies", "Configuration", "Module Imports"]
    all_critical = all(results.get(check, False) for check in critical_checks)
    
    print_next_steps(all_critical)
    
    return all_critical


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nSetup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
