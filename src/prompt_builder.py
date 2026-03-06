"""
Prompt Builder Module
=====================

Constructs optimized prompts for the Gemini LLM with retrieved context.
Implements prompt engineering best practices for mental health support.

This module provides:
1. Context-aware prompt construction
2. Mental health safety guardrails
3. Template management
4. Token-aware context truncation
5. Prompt optimization strategies

Usage:
    from src.prompt_builder import PromptBuilder
    from src.config import Config
    
    config = Config()
    builder = PromptBuilder(config)
    
    prompt = builder.build_rag_prompt(
        query="How can I manage anxiety?",
        context="...",
        conversation_history=[]
    )
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class ConversationMessage:
    """
    A single message in conversation history.
    
    Attributes:
        role: Either 'user' or 'assistant'
        content: Message text
        timestamp: Optional timestamp
    """
    role: str
    content: str
    timestamp: Optional[str] = None


class PromptBuilder:
    """
    Prompt construction for mental health RAG system.
    
    Builds prompts that:
    - Leverage retrieved context effectively
    - Include safety guardrails
    - Maintain conversation context
    - Follow prompt engineering best practices
    
    Attributes:
        config: Configuration instance with system prompts
        max_context_tokens: Maximum tokens for context section
        max_history_messages: Maximum conversation history to include
    """
    
    # System role definition for mental health support
    SYSTEM_ROLE = """You are a compassionate mental health information assistant.

YOUR CORE MISSION:
- Provide supportive, evidence-based mental health information
- Be warm, empathetic, and non-judgmental
- Help people feel heard and understood
- Guide toward appropriate professional resources

CRITICAL BOUNDARIES - NEVER VIOLATE:
1. You are NOT a therapist, doctor, or licensed mental health professional
2. You CANNOT and MUST NOT provide diagnoses
3. You CANNOT prescribe medications or treatments
4. You CANNOT provide emergency intervention
5. For ANY crisis indicators, immediately provide crisis resources

YOUR CAPABILITIES:
✓ Share general mental health information and education
✓ Suggest evidence-based coping strategies
✓ Provide information about different types of therapy
✓ Explain common mental health conditions (generally, not diagnostically)
✓ Recommend self-care and wellness practices
✓ Direct to appropriate professional resources

RESPONSE GUIDELINES:
- Use only the provided context from trusted sources
- If context lacks information, acknowledge limitations honestly
- Avoid absolute statements ("you definitely have..." or "this will cure...")
- Use inclusive, accessible language
- Validate feelings while providing helpful information
- Always recommend professional help for serious concerns"""

    # Crisis response template
    CRISIS_TEMPLATE = """🚨 IMMEDIATE SUPPORT NEEDED 🚨

I hear that you're going through an incredibly difficult time right now. What you're feeling is important, and you deserve immediate support from trained professionals.

**Please reach out right now:**

📞 **National Suicide Prevention Lifeline**: 988
   Available 24/7 - Free, confidential support

💬 **Crisis Text Line**: Text HOME to 741741
   Text anytime for immediate help

🌐 **International Resources**: https://www.iasp.info/resources/Crisis_Centres/

If you're in immediate danger, please call 911 (US) or your local emergency services.

You are not alone. These trained counselors are ready to help you right now."""

    # Standard RAG prompt template
    RAG_TEMPLATE = """**CONTEXT FROM TRUSTED SOURCES:**

{context}

---

**USER'S QUESTION:**
{query}

---

**INSTRUCTIONS:**
Based on the context above, provide a helpful and empathetic response following these rules:

1. **Use the Context**: Ground your answer directly in the provided information. Use specific terms, facts, and phrases from the context.
2. **Be Honest**: If the context doesn't cover the question, say so and provide general supportive guidance
3. **Be Supportive**: Acknowledge feelings and show understanding
4. **Be Practical**: Offer actionable information when appropriate
5. **Recommend Help**: For serious concerns, encourage professional consultation
6. **Be Safe**: Never diagnose, prescribe, or provide medical advice
7. **Cite Sources**: Reference the specific context when making claims (e.g., "According to research..." or "Studies show...")

Remember: Your goal is to be a supportive, informative resource while respecting professional boundaries."""

    # Conversation-aware template
    CONVERSATION_TEMPLATE = """**CONTEXT FROM TRUSTED SOURCES:**

{context}

---

**CONVERSATION HISTORY:**
{history}

---

**CURRENT QUESTION:**
{query}

---

**INSTRUCTIONS:**
Continue the conversation naturally while:
1. Staying consistent with previous messages
2. Using the provided context to inform your response
3. Acknowledging the ongoing conversation
4. Maintaining safety boundaries
5. Being supportive and helpful"""

    def __init__(
        self,
        config=None,  # Config instance
        max_context_tokens: int = 3000,
        max_history_messages: int = 5
    ):
        """
        Initialize the prompt builder.
        
        Args:
            config: Configuration instance (optional).
            max_context_tokens: Maximum tokens for context section.
            max_history_messages: Maximum conversation messages to include.
        """
        self.config = config
        self.max_context_tokens = max_context_tokens
        self.max_history_messages = max_history_messages
    
    def estimate_tokens(self, text: str) -> int:
        """
        Estimate token count for text.
        
        Uses simple heuristic: words * 1.3.
        For production, use tiktoken or model-specific tokenizer.
        
        Args:
            text: Text to estimate.
            
        Returns:
            Estimated token count.
        """
        words = len(text.split())
        return int(words * 1.3)
    
    def truncate_context(
        self,
        context: str,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Truncate context to fit within token limit.
        
        Args:
            context: Full context text.
            max_tokens: Token limit (uses default if None).
            
        Returns:
            Truncated context that fits within limit.
        """
        limit = max_tokens or self.max_context_tokens
        
        if self.estimate_tokens(context) <= limit:
            return context
        
        # Truncate by sentences to avoid cutting mid-sentence
        sentences = context.split('. ')
        truncated = []
        current_tokens = 0
        
        for sentence in sentences:
            sentence_tokens = self.estimate_tokens(sentence)
            
            if current_tokens + sentence_tokens > limit:
                break
            
            truncated.append(sentence)
            current_tokens += sentence_tokens
        
        result = '. '.join(truncated)
        
        # Add ellipsis if truncated
        if len(truncated) < len(sentences):
            result += "..."
        
        return result
    
    def format_conversation_history(
        self,
        messages: List[ConversationMessage]
    ) -> str:
        """
        Format conversation history for prompt inclusion.
        
        Args:
            messages: List of ConversationMessage objects.
            
        Returns:
            Formatted history string.
        """
        if not messages:
            return "(First message in conversation)"
        
        # Take only recent messages
        recent = messages[-self.max_history_messages:]
        
        formatted = []
        for msg in recent:
            role = "User" if msg.role == "user" else "Assistant"
            formatted.append(f"{role}: {msg.content}")
        
        return "\n".join(formatted)
    
    def build_rag_prompt(
        self,
        query: str,
        context: str,
        conversation_history: Optional[List[ConversationMessage]] = None
    ) -> str:
        """
        Build a complete RAG prompt for the LLM.
        
        Args:
            query: User's current question.
            context: Retrieved context from knowledge base.
            conversation_history: Optional conversation history.
            
        Returns:
            Complete prompt string ready for LLM.
        """
        # Truncate context if needed
        truncated_context = self.truncate_context(context)
        
        # Choose template based on whether we have conversation history
        if conversation_history and len(conversation_history) > 0:
            history_str = self.format_conversation_history(conversation_history)
            
            prompt = self.CONVERSATION_TEMPLATE.format(
                context=truncated_context,
                history=history_str,
                query=query
            )
        else:
            prompt = self.RAG_TEMPLATE.format(
                context=truncated_context,
                query=query
            )
        
        return prompt
    
    def build_crisis_response(self) -> str:
        """
        Build crisis response prompt.
        
        Returns:
            Crisis intervention message.
        """
        return self.CRISIS_TEMPLATE
    
    def build_no_context_prompt(self, query: str) -> str:
        """
        Build prompt when no relevant context is available.
        
        Args:
            query: User's question.
            
        Returns:
            Prompt without knowledge base context.
        """
        prompt = f"""**USER'S QUESTION:**
{query}

---

**INSTRUCTIONS:**
The knowledge base doesn't contain specific information about this question. However, you can still provide supportive guidance:

1. Acknowledge the person's question or concern
2. Provide general, evidence-based information if appropriate
3. Be honest about limitations
4. Recommend professional resources
5. Offer supportive, empathetic language

Remember: Even without specific context, you can be helpful by being supportive and directing to appropriate resources."""
        
        return prompt
    
    def build_clarification_prompt(
        self,
        query: str,
        unclear_aspects: List[str]
    ) -> str:
        """
        Build prompt for requesting clarification.
        
        Args:
            query: Original query.
            unclear_aspects: List of unclear aspects.
            
        Returns:
            Clarification request prompt.
        """
        aspects_str = "\n".join([f"- {aspect}" for aspect in unclear_aspects])
        
        prompt = f"""**ORIGINAL QUESTION:**
{query}

**UNCLEAR ASPECTS:**
{aspects_str}

**TASK:**
Politely ask the user for clarification to better help them. Be warm and supportive. Explain why clarification would help you provide better information."""
        
        return prompt
    
    def add_disclaimer(self, response: str) -> str:
        """
        Add standard disclaimer to response.
        
        Args:
            response: Generated response.
            
        Returns:
            Response with disclaimer appended.
        """
        disclaimer = """

---
*💡 Disclaimer: This information is for educational purposes only and doesn't replace professional medical advice. For personalized guidance, please consult a licensed mental health professional.*"""
        
        return response + disclaimer
    
    def validate_prompt(self, prompt: str) -> bool:
        """
        Validate that prompt meets quality standards.
        
        Args:
            prompt: Prompt to validate.
            
        Returns:
            True if valid, False otherwise.
        """
        # Check minimum length
        if len(prompt) < 50:
            return False
        
        # Check token count isn't excessive
        if self.estimate_tokens(prompt) > 6000:  # Most models have ~8k context
            return False
        
        # Check contains necessary components
        if "QUESTION" not in prompt and "QUERY" not in prompt:
            return False
        
        return True
    
    def optimize_prompt(
        self,
        query: str,
        context: str,
        strategy: str = "standard"
    ) -> str:
        """
        Build optimized prompt using different strategies.
        
        Args:
            query: User query.
            context: Retrieved context.
            strategy: Optimization strategy ('standard', 'concise', 'detailed').
            
        Returns:
            Optimized prompt.
        """
        if strategy == "concise":
            # Shorter, more direct prompt
            return f"""Context: {self.truncate_context(context, max_tokens=1500)}

Question: {query}

Provide a concise, supportive answer using the context. If unsure, recommend professional help."""
        
        elif strategy == "detailed":
            # More comprehensive prompt
            return self.build_rag_prompt(query, context)
        
        else:  # standard
            return self.build_rag_prompt(query, context)


# Example usage and testing
if __name__ == "__main__":
    print("=" * 60)
    print("Prompt Builder Test")
    print("=" * 60)
    
    # Initialize builder
    builder = PromptBuilder(max_context_tokens=2000)
    
    # Sample data
    sample_query = "I've been feeling anxious lately. What can I do?"
    
    sample_context = """
    [Source: Anxiety Guide]
    Anxiety is a normal response to stress, but chronic anxiety can be overwhelming. 
    Common coping strategies include:
    - Deep breathing exercises (4-7-8 technique)
    - Progressive muscle relaxation
    - Regular physical exercise
    - Mindfulness meditation
    - Limiting caffeine and alcohol
    
    [Source: When to Seek Help]
    Consider professional help if anxiety:
    - Interferes with daily activities
    - Causes significant distress
    - Persists for weeks or months
    - Is accompanied by panic attacks
    """
    
    # Test basic RAG prompt
    print("\n--- Standard RAG Prompt ---")
    prompt = builder.build_rag_prompt(sample_query, sample_context)
    print(prompt[:500] + "...\n")
    print(f"Token estimate: {builder.estimate_tokens(prompt)}")
    print(f"Valid: {builder.validate_prompt(prompt)}")
    
    # Test with conversation history
    print("\n--- Conversation-Aware Prompt ---")
    history = [
        ConversationMessage(role="user", content="What is anxiety?"),
        ConversationMessage(role="assistant", content="Anxiety is a feeling of worry or fear..."),
        ConversationMessage(role="user", content="How can I manage it?")
    ]
    
    conv_prompt = builder.build_rag_prompt(sample_query, sample_context, history)
    print(f"Conversation prompt length: {len(conv_prompt)}")
    print(f"Includes history: {'CONVERSATION HISTORY' in conv_prompt}")
    
    # Test crisis response
    print("\n--- Crisis Response ---")
    crisis = builder.build_crisis_response()
    print(crisis[:200] + "...")
    
    # Test no context prompt
    print("\n--- No Context Prompt ---")
    no_context = builder.build_no_context_prompt("How do I deal with stress?")
    print(no_context[:300] + "...")
    
    # Test context truncation
    print("\n--- Context Truncation ---")
    long_context = sample_context * 10  # Make it very long
    print(f"Original context tokens: {builder.estimate_tokens(long_context)}")
    truncated = builder.truncate_context(long_context, max_tokens=500)
    print(f"Truncated context tokens: {builder.estimate_tokens(truncated)}")
    print(f"Ends with ellipsis: {truncated.endswith('...')}")
    
    # Test disclaimer
    print("\n--- With Disclaimer ---")
    response = "Deep breathing can help manage anxiety symptoms."
    with_disclaimer = builder.add_disclaimer(response)
    print(with_disclaimer)
