#!/usr/bin/env python
"""
Mental Health RAG - Interactive CLI
====================================

Simple command-line interface for the production RAG pipeline.

Usage:
    python main.py
"""

import sys
from pathlib import Path

# Ensure src is in path
sys.path.insert(0, str(Path(__file__).parent))

from src.pipeline import ProductionRAGPipeline
from src.config import Config
from src.prompt_builder import ConversationMessage


def print_header():
    """Print welcome header."""
    print("\n" + "=" * 70)
    print("  Mental Health Support Assistant")
    print("  Powered by Production RAG Pipeline")
    print("=" * 70)
    print("\n⚠️  IMPORTANT: This is NOT a replacement for professional help")
    print("If you're in crisis, call 988 or text HOME to 741741\n")
    print("Type 'quit' or 'exit' to end the conversation")
    print("Type 'help' for more information")
    print("=" * 70 + "\n")


def print_help():
    """Print help information."""
    print("\n" + "-" * 70)
    print("HELP INFORMATION")
    print("-" * 70)
    print("\nCommands:")
    print("  quit/exit  - End the conversation")
    print("  help       - Show this help message")
    print("  stats      - Show system statistics")
    print("  clear      - Clear conversation history")
    print("\nAbout:")
    print("  This assistant provides general mental health information.")
    print("  It uses retrieval-augmented generation (RAG) to provide")
    print("  evidence-based responses from curated knowledge sources.")
    print("\nLimitations:")
    print("  • Cannot diagnose conditions")
    print("  • Cannot prescribe medications")
    print("  • Not a replacement for therapy")
    print("  • For serious concerns, please seek professional help")
    print("\nCrisis Resources:")
    print("  • 988 - Suicide & Crisis Lifeline")
    print("  • Text HOME to 741741 - Crisis Text Line")
    print("  • 911 - Emergency services")
    print("-" * 70 + "\n")


def main():
    """Run interactive chat session."""
    print_header()
    
    # Initialize pipeline
    print("Initializing RAG pipeline...\n")
    try:
        config = Config()
        pipeline = ProductionRAGPipeline(config, enable_logging=False)
        
        # Load knowledge base if available
        kb_path = Path("data/knowledge_base.json")
        if kb_path.exists():
            print("Loading knowledge base...")
            pipeline.ingest_and_index(str(kb_path))
        else:
            print("⚠️  No knowledge base found. Using sample data.")
            # Add minimal sample data
            pipeline.add_knowledge(
                "Anxiety management techniques include deep breathing, exercise, and mindfulness.",
                {"source": "sample", "topic": "anxiety"}
            )
        
        print("✓ Ready!\n")
        
    except Exception as e:
        print(f"\n❌ Initialization failed: {e}")
        print("\nPlease ensure:")
        print("  1. GEMINI_API_KEY is set in .env file")
        print("  2. All dependencies are installed (pip install -r requirements.txt)")
        return
    
    # Conversation loop
    conversation_history = []
    
    while True:
        try:
            # Get user input
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            # Handle commands
            if user_input.lower() in ['quit', 'exit']:
                print("\nThank you for using the Mental Health Support Assistant.")
                print("Take care! 💙\n")
                break
            
            elif user_input.lower() == 'help':
                print_help()
                continue
            
            elif user_input.lower() == 'stats':
                stats = pipeline.get_stats()
                print(f"\n--- System Statistics ---")
                print(f"Knowledge base: {stats['knowledge_base']['document_count']} documents")
                print(f"Embedding model: {stats['system']['embedding_model']}")
                print(f"LLM: {stats['system']['llm_model']}")
                print(f"Retrieval top-k: {stats['config']['retrieval_top_k']}\n")
                continue
            
            elif user_input.lower() == 'clear':
                conversation_history = []
                print("\n✓ Conversation history cleared\n")
                continue
            
            # Process query
            response, metadata = pipeline.query(
                user_input,
                conversation_history=conversation_history[:5]  # Keep last 5 messages
            )
            
            # Update conversation history
            conversation_history.append(
                ConversationMessage(role="user", content=user_input)
            )
            conversation_history.append(
                ConversationMessage(role="assistant", content=response)
            )
            
            # Print response
            print(f"\nAssistant: {response}\n")
            
            # Show metadata if crisis detected
            if metadata.get('crisis_detected'):
                print("⚠️  Crisis indicators detected. Please reach out for immediate support.")
                print("📞 988 - Available 24/7\n")
        
        except KeyboardInterrupt:
            print("\n\nConversation interrupted. Goodbye! 💙\n")
            break
        
        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("Please try again or type 'quit' to exit.\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        sys.exit(1)
