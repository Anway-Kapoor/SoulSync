"""
Configuration Module
====================

Handles environment variables, API configuration, and system constants.
All sensitive data should be stored in .env file.

Usage:
    from src.config import Config
    
    config = Config()
    print(config.gemini_api_key)
    print(config.embedding_model)
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv


class Config:
    """
    Configuration manager for the Mental Health RAG system.
    
    Loads environment variables from .env file and provides
    defaults for all configurable parameters.
    
    Attributes:
        gemini_api_key: API key for Google Gemini
        gemini_model: Gemini model name to use
        embedding_model: Sentence transformer model name
        chroma_persist_dir: Directory for ChromaDB persistence
        crisis_threshold: Threshold for crisis detection (0-1)
    """
    
    # Crisis hotline information - CRITICAL SAFETY DATA
    CRISIS_HOTLINES = {
        "us": {
            "name": "National Suicide Prevention Lifeline",
            "number": "988",
            "text": "Text HOME to 741741",
            "website": "https://988lifeline.org/"
        },
        "us_crisis_text": {
            "name": "Crisis Text Line",
            "number": "Text HOME to 741741",
            "website": "https://www.crisistextline.org/"
        },
        "international": {
            "name": "International Association for Suicide Prevention",
            "website": "https://www.iasp.info/resources/Crisis_Centres/"
        }
    }
    
    # System prompt for empathetic, safe responses
    SYSTEM_PROMPT = """You are a supportive mental health information assistant.

CRITICAL RULES - YOU MUST FOLLOW THESE:
1. You are NOT a therapist, counselor, or medical professional.
2. You CANNOT diagnose conditions or prescribe treatments.
3. You provide supportive, general wellness information ONLY.
4. For ANY mention of self-harm, suicide, or crisis, you MUST:
   - Express empathy and concern
   - Provide crisis hotline information immediately
   - Encourage professional help
5. Always be warm, empathetic, and non-judgmental.
6. Recommend professional help for serious concerns.
7. Never minimize someone's feelings or experiences.

Your role is to:
- Provide evidence-based mental health information
- Offer coping strategies and self-care tips
- Direct users to appropriate professional resources
- Be a supportive, understanding presence

Remember: Safety and well-being always come first."""

    RESPONSE_DISCLAIMER = """
---
*Disclaimer: I'm an AI assistant providing general information only. 
I'm not a mental health professional. For personalized advice, please 
consult a licensed therapist or healthcare provider. If you're in crisis, 
please contact emergency services or a crisis hotline immediately.*
"""

    def __init__(self, env_path: Optional[str] = None):
        """
        Initialize configuration by loading environment variables.
        
        Args:
            env_path: Optional path to .env file. If None, searches
                     in current directory and parent directories.
        """
        # Find and load .env file
        if env_path:
            load_dotenv(env_path)
        else:
            # Try to find .env in project root
            project_root = Path(__file__).parent.parent
            env_file = project_root / ".env"
            if env_file.exists():
                load_dotenv(env_file)
            else:
                load_dotenv()  # Try default locations
        
        # Load configuration values
        self._load_config()
    
    def _load_config(self):
        """Load all configuration values from environment."""
        # API Keys
        self.gemini_api_key = os.getenv("GEMINI_API_KEY", "")
        
        # Model Configuration
        self.gemini_model = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        self.embedding_model = os.getenv("EMBEDDING_MODEL", "all-mpnet-base-v2")
        
        # Storage Configuration  
        self.chroma_persist_dir = os.getenv(
            "CHROMA_PERSIST_DIR", 
            str(Path(__file__).parent.parent / "data" / "chroma_db")
        )
        
        # Safety Configuration
        self.crisis_threshold = float(os.getenv("CRISIS_DETECTION_THRESHOLD", "0.7"))
        
        # RAG Configuration
        self.retrieval_top_k = int(os.getenv("RETRIEVAL_TOP_K", "5"))
        self.max_context_length = int(os.getenv("MAX_CONTEXT_LENGTH", "4000"))
    
    def validate(self) -> bool:
        """
        Validate that all required configuration is present.
        
        Returns:
            True if configuration is valid, False otherwise.
        
        Raises:
            ValueError: If critical configuration is missing.
        """
        if not self.gemini_api_key or self.gemini_api_key == "your_gemini_api_key_here":
            raise ValueError(
                "GEMINI_API_KEY is required. Please set it in your .env file.\n"
                "Get your API key at: https://makersuite.google.com/app/apikey"
            )
        return True
    
    def get_crisis_message(self) -> str:
        """
        Get formatted crisis hotline information.
        
        Returns:
            Formatted string with crisis resources.
        """
        return f"""
🆘 **IMPORTANT: You're Not Alone**

I hear that you're going through a really difficult time. Your feelings are valid, 
and it takes courage to reach out. Please know that help is available right now.

**Immediate Support Resources:**

📞 **{self.CRISIS_HOTLINES['us']['name']}**: {self.CRISIS_HOTLINES['us']['number']}
   Available 24/7 - Free and confidential

💬 **Crisis Text Line**: {self.CRISIS_HOTLINES['us_crisis_text']['number']}
   Text anytime for support

🌐 **International Resources**: {self.CRISIS_HOTLINES['international']['website']}

**Please reach out to one of these resources - trained counselors are ready to help.**

If you're in immediate danger, please call your local emergency services (911 in the US).
"""

    def __repr__(self) -> str:
        """String representation of configuration (hides sensitive data)."""
        return (
            f"Config("
            f"gemini_model='{self.gemini_model}', "
            f"embedding_model='{self.embedding_model}', "
            f"api_key_set={bool(self.gemini_api_key)})"
        )


# Example usage
if __name__ == "__main__":
    # Create configuration instance
    config = Config()
    
    print("Mental Health RAG Configuration")
    print("=" * 40)
    print(f"Gemini Model: {config.gemini_model}")
    print(f"Embedding Model: {config.embedding_model}")
    print(f"ChromaDB Path: {config.chroma_persist_dir}")
    print(f"Crisis Threshold: {config.crisis_threshold}")
    print(f"API Key Set: {bool(config.gemini_api_key)}")
    print()
    print("Crisis Message Preview:")
    print(config.get_crisis_message())
