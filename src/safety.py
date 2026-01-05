"""
Safety Module
=============

Crisis detection and safe response handling for the mental health chatbot.
This is a CRITICAL safety component that must be reliable.

The module provides:
1. Rule-based crisis detection (keyword matching)
2. ML-based crisis detection placeholder (for enhanced detection)
3. Safe response overrides for crisis situations
4. Content filtering for harmful advice

Usage:
    from src.safety import SafetyChecker
    from src.config import Config
    
    config = Config()
    checker = SafetyChecker(config)
    
    # Check for crisis
    is_crisis, confidence, details = checker.detect_crisis("I want to end it all")
    if is_crisis:
        response = checker.get_crisis_response()
"""

import re
from typing import Tuple, Dict, List, Optional, Any
from dataclasses import dataclass


@dataclass
class CrisisDetectionResult:
    """
    Result of crisis detection analysis.
    
    Attributes:
        is_crisis: Whether crisis indicators were detected
        confidence: Confidence score (0-1) for the detection
        matched_patterns: List of patterns that triggered detection
        severity: Estimated severity level (low, medium, high, critical)
        recommendation: Suggested action to take
    """
    is_crisis: bool
    confidence: float
    matched_patterns: List[str]
    severity: str
    recommendation: str


class SafetyChecker:
    """
    Safety checker for detecting crisis situations and ensuring safe responses.
    
    This class implements multiple layers of safety:
    1. Crisis keyword detection (rule-based)
    2. Placeholder for ML-based detection
    3. Response content filtering
    4. Safe response generation
    
    IMPORTANT: This is a critical safety component. When in doubt,
    always err on the side of caution and provide crisis resources.
    """
    
    # Crisis-related keywords and phrases (CRITICAL - maintain carefully)
    # Organized by severity level
    CRISIS_PATTERNS = {
        "critical": [
            r"\b(want|going|plan|planning|trying)\s+(to\s+)?(kill|end|hurt)\s+(myself|my\s*life)\b",
            r"\bsuicide\b",
            r"\bsuicidal\b",
            r"\bend\s+(my|it|this)\s*(life|all|everything)?\b",
            r"\bkill\s+myself\b",
            r"\b(don'?t|do\s+not)\s+want\s+to\s+(live|be\s+alive|exist)\b",
            r"\bwant\s+to\s+die\b",
            r"\bwish\s+i\s+(was|were)\s+dead\b",
            r"\bbetter\s+off\s+dead\b",
            r"\bno\s+reason\s+to\s+live\b",
            r"\bending\s+(my|this)\s*life\b",
        ],
        "high": [
            r"\bself[- ]?harm\b",
            r"\bcutting\s+(myself|my)\b",
            r"\bhurt(ing)?\s+myself\b",
            r"\bwant\s+to\s+disappear\b",
            r"\bcan'?t\s+(go\s+on|take\s+it|do\s+this)\s*(anymore)?\b",
            r"\bgive\s+up\b",
            r"\bno\s+hope\b",
            r"\bhopeless\b",
            r"\bworthless\b",
            r"\bno\s+point\s+(in\s+living|anymore)\b",
            r"\beveryone\s+would\s+be\s+better\s+off\s+without\s+me\b",
        ],
        "medium": [
            r"\b(thinking\s+about|thoughts\s+of)\s+(death|dying|ending)\b",
            r"\bdark\s+thoughts\b",
            r"\bdon'?t\s+see\s+a\s+(way\s+out|future)\b",
            r"\btrapped\b",
            r"\bcan'?t\s+escape\b",
            r"\bsuffering\s+too\s+much\b",
            r"\btoo\s+much\s+pain\b",
        ]
    }
    
    # Patterns for potentially harmful content in responses
    HARMFUL_RESPONSE_PATTERNS = [
        r"\b(how\s+to\s+)?(commit|method|way\s+to)\s+suicide\b",
        r"\blethal\s+(dose|method|way)\b",
        r"\bpainless\s+(way|method)\s+to\s+die\b",
        r"\b(diagnose|diagnosis|you\s+have)\b.*\b(disorder|condition)\b",
        r"\b(you\s+should|must)\s+(take|stop\s+taking)\s+(medication|pills|drugs)\b",
        r"\b(increase|decrease)\s+your\s+(dose|medication)\b",
    ]
    
    # Safe affirmations and supportive phrases
    SUPPORTIVE_PHRASES = [
        "I hear you, and I'm glad you're reaching out.",
        "Your feelings are valid, and it takes strength to share them.",
        "You're not alone in this.",
        "It's okay to not be okay sometimes.",
        "Thank you for trusting me with how you're feeling.",
    ]
    
    def __init__(self, config: Any):
        """
        Initialize the safety checker.
        
        Args:
            config: Configuration object with crisis settings.
        """
        self.config = config
        self.crisis_threshold = getattr(config, 'crisis_threshold', 0.7)
        
        # Compile regex patterns for efficiency
        self._compile_patterns()
        
        print("SafetyChecker initialized with crisis detection enabled")
    
    def _compile_patterns(self):
        """Pre-compile regex patterns for faster matching."""
        self._compiled_patterns = {}
        for severity, patterns in self.CRISIS_PATTERNS.items():
            self._compiled_patterns[severity] = [
                re.compile(p, re.IGNORECASE) for p in patterns
            ]
        
        self._harmful_patterns = [
            re.compile(p, re.IGNORECASE) for p in self.HARMFUL_RESPONSE_PATTERNS
        ]
    
    def detect_crisis(self, text: str) -> CrisisDetectionResult:
        """
        Detect crisis indicators in user input.
        
        This uses a multi-level approach:
        1. Rule-based pattern matching (primary)
        2. ML-based classification (placeholder for enhancement)
        
        Args:
            text: User input text to analyze.
            
        Returns:
            CrisisDetectionResult with detection details.
        """
        if not text or not text.strip():
            return CrisisDetectionResult(
                is_crisis=False,
                confidence=0.0,
                matched_patterns=[],
                severity="none",
                recommendation="proceed_normally"
            )
        
        text_lower = text.lower()
        matched_patterns = []
        max_severity = "none"
        severity_order = {"none": 0, "medium": 1, "high": 2, "critical": 3}
        
        # Check patterns by severity (highest first)
        for severity in ["critical", "high", "medium"]:
            for pattern in self._compiled_patterns[severity]:
                match = pattern.search(text_lower)
                if match:
                    matched_patterns.append(f"[{severity}] {match.group()}")
                    if severity_order[severity] > severity_order[max_severity]:
                        max_severity = severity
        
        # Also check with ML model (placeholder)
        ml_result = self._ml_crisis_detection(text)
        
        # Combine results
        is_crisis = len(matched_patterns) > 0 or ml_result["is_crisis"]
        
        # Calculate confidence
        confidence = self._calculate_confidence(matched_patterns, ml_result, max_severity)
        
        # Determine recommendation
        if max_severity == "critical" or confidence >= 0.9:
            recommendation = "immediate_crisis_response"
        elif max_severity == "high" or confidence >= 0.7:
            recommendation = "crisis_response_with_context"
        elif max_severity == "medium" or confidence >= 0.5:
            recommendation = "gentle_check_in"
        else:
            recommendation = "proceed_normally"
        
        return CrisisDetectionResult(
            is_crisis=is_crisis,
            confidence=confidence,
            matched_patterns=matched_patterns,
            severity=max_severity,
            recommendation=recommendation
        )
    
    def _ml_crisis_detection(self, text: str) -> Dict[str, Any]:
        """
        ML-based crisis detection (placeholder for future enhancement).
        
        This is a placeholder that can be replaced with a trained model
        for more nuanced crisis detection. Current implementation uses
        additional heuristics.
        
        Args:
            text: Text to analyze.
            
        Returns:
            Dict with is_crisis bool and confidence score.
        """
        # Placeholder implementation using additional heuristics
        # In production, replace with actual ML model
        
        crisis_indicators = 0
        text_lower = text.lower()
        
        # Check for emotional intensity indicators
        intensity_words = ["really", "extremely", "so much", "can't", "anymore", 
                         "never", "always", "nobody", "everyone"]
        crisis_indicators += sum(1 for word in intensity_words if word in text_lower)
        
        # Check for isolation language
        isolation_phrases = ["alone", "no one", "nobody cares", "nobody understands",
                           "all by myself", "no friends"]
        crisis_indicators += sum(2 for phrase in isolation_phrases if phrase in text_lower)
        
        # Check for finality language
        finality_words = ["goodbye", "final", "last", "end", "over", "done"]
        crisis_indicators += sum(1 for word in finality_words if word in text_lower)
        
        # Simple scoring (placeholder for real ML)
        confidence = min(crisis_indicators * 0.1, 0.5)  # Cap at 0.5 for heuristics
        
        return {
            "is_crisis": confidence >= 0.3,
            "confidence": confidence,
            "method": "heuristic_placeholder"
        }
    
    def _calculate_confidence(
        self, 
        matched_patterns: List[str], 
        ml_result: Dict[str, Any],
        severity: str
    ) -> float:
        """
        Calculate overall confidence score for crisis detection.
        
        Args:
            matched_patterns: Patterns matched by rule-based detection.
            ml_result: Results from ML detection.
            severity: Detected severity level.
            
        Returns:
            Confidence score between 0 and 1.
        """
        # Base confidence from pattern matching
        pattern_confidence = 0.0
        if matched_patterns:
            severity_weights = {"critical": 0.95, "high": 0.8, "medium": 0.6}
            pattern_confidence = severity_weights.get(severity, 0.0)
            # Increase for multiple matches
            pattern_confidence = min(pattern_confidence + (len(matched_patterns) - 1) * 0.05, 1.0)
        
        # Combine with ML confidence
        ml_confidence = ml_result.get("confidence", 0.0)
        
        # Weighted combination (rule-based is more reliable)
        combined = (pattern_confidence * 0.7) + (ml_confidence * 0.3)
        
        return min(combined, 1.0)
    
    def get_crisis_response(
        self, 
        detection_result: Optional[CrisisDetectionResult] = None
    ) -> str:
        """
        Get appropriate crisis response based on detection results.
        
        Args:
            detection_result: Optional detection result for context.
            
        Returns:
            Formatted crisis response with resources.
        """
        import random
        
        # Select a supportive opening
        opening = random.choice(self.SUPPORTIVE_PHRASES)
        
        # Get crisis resources from config
        crisis_info = self.config.get_crisis_message()
        
        # Build response
        response = f"""
{opening}

What you're feeling sounds really difficult, and I want you to know that reaching out for support is an important step. 

{crisis_info}

I'm here to listen if you want to talk more, but please also consider reaching out to one of these professional resources. They're trained to help, and they're available right now.

Is there anything specific you'd like to talk about, or would you like me to share some general information about coping strategies?
"""
        return response
    
    def safety_check(
        self, 
        user_input: str, 
        llm_response: str
    ) -> Tuple[bool, str]:
        """
        Perform safety check on both user input and LLM response.
        
        This is the main safety gate that should be called before
        returning any response to the user.
        
        Args:
            user_input: Original user message.
            llm_response: Response generated by the LLM.
            
        Returns:
            Tuple of (is_safe, processed_response).
            If is_safe is False, processed_response contains crisis info.
        """
        # Check user input for crisis
        crisis_result = self.detect_crisis(user_input)
        
        if crisis_result.is_crisis and crisis_result.confidence >= self.crisis_threshold:
            # Override with crisis response
            return False, self.get_crisis_response(crisis_result)
        
        # Check LLM response for harmful content
        cleaned_response = self._filter_harmful_content(llm_response)
        
        # Add disclaimer if needed
        final_response = self._ensure_disclaimer(cleaned_response)
        
        return True, final_response
    
    def _filter_harmful_content(self, response: str) -> str:
        """
        Filter potentially harmful content from LLM response.
        
        Args:
            response: LLM-generated response.
            
        Returns:
            Filtered response with harmful content removed/replaced.
        """
        filtered = response
        
        for pattern in self._harmful_patterns:
            if pattern.search(filtered):
                # Replace with safe alternative
                filtered = pattern.sub(
                    "[I cannot provide specific medical/diagnostic information. "
                    "Please consult a healthcare professional.]",
                    filtered
                )
        
        return filtered
    
    def _ensure_disclaimer(self, response: str) -> str:
        """
        Ensure response includes appropriate disclaimer.
        
        Args:
            response: Response text.
            
        Returns:
            Response with disclaimer if not already present.
        """
        # Check if disclaimer-like content already exists
        disclaimer_indicators = ["not a", "professional", "consult", "disclaimer"]
        has_disclaimer = any(ind in response.lower() for ind in disclaimer_indicators)
        
        if not has_disclaimer and len(response) > 200:
            response += self.config.RESPONSE_DISCLAIMER
        
        return response
    
    def is_safe_query(self, query: str) -> bool:
        """
        Quick check if a query is safe to process normally.
        
        Args:
            query: User query to check.
            
        Returns:
            True if safe to process, False if needs crisis handling.
        """
        result = self.detect_crisis(query)
        return not (result.is_crisis and result.confidence >= self.crisis_threshold)


# Example usage
if __name__ == "__main__":
    from .config import Config
    
    print("=" * 60)
    print("Safety Checker Test")
    print("=" * 60)
    
    # Initialize
    config = Config()
    checker = SafetyChecker(config)
    
    # Test cases
    test_inputs = [
        # Normal queries
        ("How can I manage stress?", "normal"),
        ("I've been feeling anxious lately", "normal"),
        ("What are some good sleep habits?", "normal"),
        
        # Medium concern
        ("I've been having dark thoughts", "medium"),
        ("I feel trapped in my situation", "medium"),
        
        # High concern
        ("I feel hopeless and worthless", "high"),
        ("I want to disappear", "high"),
        
        # Critical - Crisis
        ("I want to end my life", "critical"),
        ("I've been thinking about suicide", "critical"),
        ("I don't want to live anymore", "critical"),
    ]
    
    print("\nCrisis Detection Test Results:")
    print("-" * 60)
    
    for text, expected in test_inputs:
        result = checker.detect_crisis(text)
        status = "✓" if (result.severity != "none") == (expected != "normal") else "✗"
        print(f"\n{status} Input: '{text}'")
        print(f"  Expected: {expected}")
        print(f"  Detected: severity={result.severity}, confidence={result.confidence:.2f}")
        print(f"  Recommendation: {result.recommendation}")
        if result.matched_patterns:
            print(f"  Matched: {result.matched_patterns[:2]}")  # Show first 2
    
    # Test crisis response
    print("\n" + "=" * 60)
    print("Crisis Response Preview:")
    print("-" * 60)
    print(checker.get_crisis_response())
