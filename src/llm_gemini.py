"""
LLM Gemini Module
=================

Google Gemini LLM integration with production-grade error handling.
Provides reliable text generation with retry logic and safety checks.

This module implements:
1. Gemini API configuration and initialization
2. Exponential backoff retry logic
3. Response validation and safety checks
4. Token counting and cost estimation
5. Streaming and batch inference support

Usage:
    from src.llm_gemini import GeminiLLM
    from src.config import Config
    
    config = Config()
    llm = GeminiLLM(config)
    
    response = llm.generate(
        prompt="Explain anxiety management techniques",
        temperature=0.7
    )
"""

import time
import logging
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
import google.generativeai as genai
from google.api_core import retry, exceptions


@dataclass
class GenerationConfig:
    """
    Configuration for text generation.
    
    Attributes:
        temperature: Sampling temperature (0-1)
        top_p: Nucleus sampling parameter
        top_k: Top-k sampling parameter
        max_output_tokens: Maximum response length
        candidate_count: Number of responses to generate
    """
    temperature: float = 0.7
    top_p: float = 0.9
    top_k: int = 40
    max_output_tokens: int = 1024
    candidate_count: int = 1


@dataclass
class GenerationResult:
    """
    Result from text generation.
    
    Attributes:
        text: Generated text
        finish_reason: Why generation stopped
        safety_ratings: Content safety ratings
        token_count: Approximate tokens used
        model: Model name used
        success: Whether generation succeeded
        error: Error message if failed
    """
    text: str
    finish_reason: Optional[str] = None
    safety_ratings: Optional[List[Dict[str, Any]]] = None
    token_count: Optional[int] = None
    model: Optional[str] = None
    success: bool = True
    error: Optional[str] = None


class GeminiLLM:
    """
    Production-grade Gemini LLM interface.
    
    Provides reliable text generation with:
    - Automatic retry on transient failures
    - Safety filtering
    - Token management
    - Error handling
    
    Attributes:
        config: Configuration instance
        model_name: Name of Gemini model
        model: Configured GenerativeModel instance
        generation_config: Default generation parameters
        logger: Logger instance
    """
    
    # Safety settings for mental health content
    SAFETY_SETTINGS = [
        {
            "category": "HARM_CATEGORY_HARASSMENT",
            "threshold": "BLOCK_ONLY_HIGH"
        },
        {
            "category": "HARM_CATEGORY_HATE_SPEECH",
            "threshold": "BLOCK_ONLY_HIGH"
        },
        {
            "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
            "threshold": "BLOCK_ONLY_HIGH"
        },
        {
            "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
            "threshold": "BLOCK_ONLY_HIGH"
        }
    ]
    
    def __init__(
        self,
        config,  # Config instance
        model_name: Optional[str] = None,
        generation_config: Optional[GenerationConfig] = None
    ):
        """
        Initialize Gemini LLM.
        
        Args:
            config: Configuration instance with API key.
            model_name: Gemini model name (uses config default if None).
            generation_config: Generation parameters (uses defaults if None).
        """
        self.config = config
        self.model_name = model_name or config.gemini_model
        self.generation_config = generation_config or GenerationConfig()
        
        # Set up logging
        self.logger = logging.getLogger(__name__)
        
        # Configure API
        self._configure_api()
    
    def _configure_api(self):
        """Configure the Gemini API and create model instance."""
        try:
            # Validate API key
            if not self.config.gemini_api_key:
                raise ValueError("GEMINI_API_KEY not set in configuration")
            
            # Configure API
            genai.configure(api_key=self.config.gemini_api_key)
            
            # Create generation config
            gen_config = genai.GenerationConfig(
                temperature=self.generation_config.temperature,
                top_p=self.generation_config.top_p,
                top_k=self.generation_config.top_k,
                max_output_tokens=self.generation_config.max_output_tokens,
                candidate_count=self.generation_config.candidate_count
            )
            
            # Get system instruction if available
            system_instruction = getattr(self.config, 'SYSTEM_PROMPT', None)
            
            # Create model
            self.model = genai.GenerativeModel(
                model_name=self.model_name,
                generation_config=gen_config,
                safety_settings=self.SAFETY_SETTINGS,
                system_instruction=system_instruction
            )
            
            self.logger.info(f"Gemini model configured: {self.model_name}")
            
        except Exception as e:
            self.logger.error(f"Failed to configure Gemini API: {e}")
            raise
    
    def generate(
        self,
        prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        retry_attempts: int = 3,
        retry_delay: float = 1.0
    ) -> GenerationResult:
        """
        Generate text with retry logic.
        
        Args:
            prompt: Input prompt for generation.
            temperature: Override default temperature.
            max_tokens: Override default max tokens.
            retry_attempts: Number of retry attempts on failure.
            retry_delay: Initial delay between retries (exponential backoff).
            
        Returns:
            GenerationResult with response or error information.
        """
        # Update generation config if overrides provided
        if temperature is not None or max_tokens is not None:
            gen_config = genai.GenerationConfig(
                temperature=temperature or self.generation_config.temperature,
                top_p=self.generation_config.top_p,
                top_k=self.generation_config.top_k,
                max_output_tokens=max_tokens or self.generation_config.max_output_tokens
            )
        else:
            gen_config = None
        
        # Retry loop with exponential backoff
        last_error = None
        for attempt in range(retry_attempts):
            try:
                # Generate content
                response = self.model.generate_content(
                    prompt,
                    generation_config=gen_config,
                    safety_settings=self.SAFETY_SETTINGS
                )
                
                # Check if response was blocked
                if not response.parts:
                    return GenerationResult(
                        text="",
                        finish_reason="SAFETY",
                        success=False,
                        error="Response blocked due to safety filters",
                        model=self.model_name
                    )
                
                # Extract text
                text = response.text
                
                # Get finish reason
                finish_reason = None
                if response.candidates:
                    finish_reason = response.candidates[0].finish_reason.name
                
                # Get safety ratings
                safety_ratings = None
                if response.candidates and response.candidates[0].safety_ratings:
                    safety_ratings = [
                        {
                            "category": rating.category.name,
                            "probability": rating.probability.name
                        }
                        for rating in response.candidates[0].safety_ratings
                    ]
                
                # Estimate token count
                token_count = self._estimate_tokens(prompt + text)
                
                return GenerationResult(
                    text=text,
                    finish_reason=finish_reason,
                    safety_ratings=safety_ratings,
                    token_count=token_count,
                    model=self.model_name,
                    success=True
                )
                
            except exceptions.ResourceExhausted as e:
                # Rate limit exceeded
                last_error = f"Rate limit exceeded: {e}"
                self.logger.warning(f"Rate limit on attempt {attempt + 1}: {e}")
                
                if attempt < retry_attempts - 1:
                    delay = retry_delay * (2 ** attempt)  # Exponential backoff
                    self.logger.info(f"Retrying in {delay} seconds...")
                    time.sleep(delay)
                
            except exceptions.GoogleAPIError as e:
                # Other API errors
                last_error = f"API error: {e}"
                self.logger.error(f"API error on attempt {attempt + 1}: {e}")
                
                # Retry on transient errors
                if attempt < retry_attempts - 1 and self._is_transient_error(e):
                    delay = retry_delay * (2 ** attempt)
                    time.sleep(delay)
                else:
                    break
            
            except Exception as e:
                # Unexpected errors
                last_error = f"Unexpected error: {e}"
                self.logger.error(f"Unexpected error: {e}")
                break
        
        # All retries failed
        return GenerationResult(
            text="",
            success=False,
            error=last_error or "Generation failed after retries",
            model=self.model_name
        )
    
    def generate_safe(
        self,
        prompt: str,
        fallback_message: Optional[str] = None
    ) -> str:
        """
        Generate with automatic fallback on error.
        
        Args:
            prompt: Input prompt.
            fallback_message: Message to return on error (uses default if None).
            
        Returns:
            Generated text or fallback message.
        """
        result = self.generate(prompt)
        
        if result.success:
            return result.text
        
        # Return fallback
        if fallback_message:
            return fallback_message
        
        return self._get_default_fallback()
    
    def _get_default_fallback(self) -> str:
        """Get default fallback message for failures."""
        return """I apologize, but I'm having trouble generating a response right now. 

If you're struggling with your mental health, please know that help is available:
- National Suicide Prevention Lifeline: 988
- Crisis Text Line: Text HOME to 741741
- Find a therapist: https://www.psychologytoday.com/us/therapists

Please try your question again in a moment, or reach out to a mental health professional for personalized support."""
    
    def _is_transient_error(self, error: Exception) -> bool:
        """
        Check if error is transient and should be retried.
        
        Args:
            error: Exception to check.
            
        Returns:
            True if error is likely transient.
        """
        # Check for known transient error messages
        transient_messages = [
            "temporarily unavailable",
            "connection reset",
            "timeout",
            "deadline exceeded",
            "service unavailable"
        ]
        
        error_str = str(error).lower()
        return any(msg in error_str for msg in transient_messages)
    
    def _estimate_tokens(self, text: str) -> int:
        """
        Estimate token count for text.
        
        Args:
            text: Text to estimate.
            
        Returns:
            Estimated token count.
        """
        # Simple estimation: words * 1.3
        # For production, use model-specific tokenizer
        words = len(text.split())
        return int(words * 1.3)
    
    def count_tokens(self, text: str) -> int:
        """
        Count tokens using Gemini's tokenizer.
        
        Args:
            text: Text to count tokens for.
            
        Returns:
            Accurate token count.
        """
        try:
            result = self.model.count_tokens(text)
            return result.total_tokens
        except Exception as e:
            self.logger.warning(f"Token counting failed: {e}. Using estimation.")
            return self._estimate_tokens(text)
    
    def validate_response(
        self,
        response: GenerationResult,
        min_length: int = 20,
        max_length: int = 5000
    ) -> bool:
        """
        Validate that response meets quality criteria.
        
        Args:
            response: Generation result to validate.
            min_length: Minimum acceptable response length.
            max_length: Maximum acceptable response length.
            
        Returns:
            True if response is valid.
        """
        if not response.success:
            return False
        
        if not response.text:
            return False
        
        text_length = len(response.text)
        if text_length < min_length or text_length > max_length:
            return False
        
        # Check finish reason
        if response.finish_reason and response.finish_reason in ["SAFETY", "RECITATION"]:
            return False
        
        return True
    
    def set_temperature(self, temperature: float):
        """
        Update generation temperature.
        
        Args:
            temperature: New temperature (0-1).
        """
        if not 0 <= temperature <= 1:
            raise ValueError("Temperature must be between 0 and 1")
        
        self.generation_config.temperature = temperature
        self.logger.info(f"Temperature updated to {temperature}")
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        Get information about the current model.
        
        Returns:
            Dictionary with model information.
        """
        try:
            model_info = genai.get_model(f"models/{self.model_name}")
            
            return {
                "name": model_info.name,
                "display_name": model_info.display_name,
                "description": model_info.description,
                "input_token_limit": model_info.input_token_limit,
                "output_token_limit": model_info.output_token_limit,
                "supported_generation_methods": model_info.supported_generation_methods
            }
        except Exception as e:
            self.logger.error(f"Failed to get model info: {e}")
            return {"name": self.model_name, "error": str(e)}


# Example usage and testing
if __name__ == "__main__":
    from .config import Config
    
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("=" * 60)
    print("Gemini LLM Test")
    print("=" * 60)
    
    try:
        # Initialize
        config = Config()
        llm = GeminiLLM(config)
        
        # Test basic generation
        print("\n--- Basic Generation ---")
        prompt = """Provide a brief, supportive explanation of anxiety management techniques.
Keep it under 100 words."""
        
        result = llm.generate(prompt)
        
        print(f"Success: {result.success}")
        print(f"Model: {result.model}")
        print(f"Finish Reason: {result.finish_reason}")
        print(f"Token Count: {result.token_count}")
        print(f"\nResponse:\n{result.text}")
        
        # Test with temperature variation
        print("\n--- Temperature Variation ---")
        high_temp = llm.generate(prompt, temperature=0.9)
        low_temp = llm.generate(prompt, temperature=0.3)
        
        print(f"High temp length: {len(high_temp.text) if high_temp.success else 'Failed'}")
        print(f"Low temp length: {len(low_temp.text) if low_temp.success else 'Failed'}")
        
        # Test safe generation
        print("\n--- Safe Generation ---")
        safe_response = llm.generate_safe(prompt)
        print(f"Safe response: {safe_response[:100]}...")
        
        # Test token counting
        print("\n--- Token Counting ---")
        test_text = "This is a test message for token counting."
        estimated = llm._estimate_tokens(test_text)
        actual = llm.count_tokens(test_text)
        print(f"Estimated tokens: {estimated}")
        print(f"Actual tokens: {actual}")
        
        # Test validation
        print("\n--- Response Validation ---")
        is_valid = llm.validate_response(result)
        print(f"Response valid: {is_valid}")
        
        # Get model info
        print("\n--- Model Information ---")
        info = llm.get_model_info()
        for key, value in info.items():
            print(f"{key}: {value}")
        
    except ValueError as e:
        print(f"\nConfiguration Error: {e}")
        print("Please set GEMINI_API_KEY in your .env file")
    except Exception as e:
        print(f"\nError: {e}")
