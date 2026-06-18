"""Google Gemini LLM service with retry logic and fallback support."""

import json
import logging
import os
import time
from typing import Any

logger = logging.getLogger(__name__)

# Token estimation constant
CHARS_PER_TOKEN_ESTIMATE = 4


def _estimate_tokens(text: str) -> int:
    """Estimate token count from text length."""
    return max(1, len(text) // CHARS_PER_TOKEN_ESTIMATE)


class GeminiService:
    """Service for interacting with Google Gemini API.

    Features:
    - Structured prompt handling
    - Automatic retries with exponential backoff
    - Graceful fallback to mock responses when API is unavailable
    - Token usage tracking
    """

    def __init__(self, max_retries: int = 3, temperature: float = 0.0) -> None:
        self.max_retries = max_retries
        self.temperature = temperature
        self._api_key = os.environ.get("GEMINI_API_KEY", "")
        self._model_name = "gemini-2.0-flash"
        self._client = None
        self._model = None
        self._initialized = False
        self._init_client()

    def _init_client(self) -> None:
        """Initialize the Gemini client."""
        if not self._api_key:
            logger.warning("GEMINI_API_KEY not set. Will use mock responses.")
            return
        try:
            import google.generativeai as genai
            genai.configure(api_key=self._api_key)
            self._model = genai.GenerativeModel(
                model_name=self._model_name,
                generation_config=genai.GenerationConfig(
                    temperature=self.temperature,
                    response_mime_type="application/json",
                ),
            )
            self._initialized = True
            logger.info("Gemini client initialized successfully with model: %s", self._model_name)
        except Exception as e:
            logger.error("Failed to initialize Gemini client: %s", e)
            self._initialized = False

    def generate(
        self,
        prompt: str,
        context: str = "",
    ) -> dict[str, Any]:
        """Generate a response from Gemini.

        Args:
            prompt: The instruction/system prompt.
            context: Additional context to include.

        Returns:
            Dictionary with 'response' (parsed JSON), 'tokens_used' (int),
            and 'estimated' (bool).
        """
        full_prompt = f"{prompt}\n\n{context}".strip() if context else prompt
        input_tokens = _estimate_tokens(full_prompt)

        if not self._initialized:
            logger.info("Using mock response (Gemini not initialized)")
            return self._mock_response(full_prompt, input_tokens)

        last_error: Exception | None = None
        for attempt in range(1, self.max_retries + 1):
            try:
                response = self._model.generate_content(full_prompt)

                # Extract token metadata
                estimated = False
                try:
                    usage = response.usage_metadata
                    total_tokens = (
                        getattr(usage, "total_token_count", 0)
                        or getattr(usage, "prompt_token_count", 0) + getattr(usage, "candidates_token_count", 0)
                    )
                    if total_tokens == 0:
                        total_tokens = input_tokens + _estimate_tokens(response.text)
                        estimated = True
                except Exception:
                    total_tokens = input_tokens + _estimate_tokens(response.text)
                    estimated = True

                # Parse JSON response
                text = response.text.strip()
                parsed = json.loads(text)

                logger.info(
                    "Gemini response received (attempt %d, tokens: %d, estimated: %s)",
                    attempt, total_tokens, estimated,
                )
                return {
                    "response": parsed,
                    "tokens_used": total_tokens,
                    "estimated": estimated,
                    "input_length": len(full_prompt),
                }

            except json.JSONDecodeError as e:
                logger.warning("JSON parse error on attempt %d: %s", attempt, e)
                # Try to extract JSON from the response text
                try:
                    text = response.text.strip()
                    start = text.find("{")
                    end = text.rfind("}") + 1
                    if start != -1 and end > start:
                        parsed = json.loads(text[start:end])
                        total_tokens = input_tokens + _estimate_tokens(text)
                        return {
                            "response": parsed,
                            "tokens_used": total_tokens,
                            "estimated": True,
                            "input_length": len(full_prompt),
                        }
                except Exception:
                    pass
                last_error = e

            except Exception as e:
                logger.warning("Gemini API error on attempt %d: %s", attempt, e)
                last_error = e

            if attempt < self.max_retries:
                wait_time = 2 ** attempt
                logger.info("Retrying in %d seconds...", wait_time)
                time.sleep(wait_time)

        logger.error("All %d attempts failed. Falling back to mock response. Last error: %s", self.max_retries, last_error)
        return self._mock_response(full_prompt, input_tokens)

    def _mock_response(self, prompt: str, input_tokens: int) -> dict[str, Any]:
        """Generate a mock response based on prompt content.

        Used as fallback when Gemini API is unavailable.
        """
        prompt_lower = prompt.lower()
        output_tokens = 15

        if "sentiment analysis specialist" in prompt_lower:
            # Detect sentiment from keywords
            negative_words = ["not", "issue", "problem", "fail", "error", "wrong", "frustrated",
                              "angry", "terrible", "worst", "never", "urgently", "duplicate",
                              "deducted", "twice", "not responding", "complaint"]
            positive_words = ["thank", "great", "excellent", "happy", "love", "perfect", "good", "pleased"]

            neg_count = sum(1 for w in negative_words if w in prompt_lower)
            pos_count = sum(1 for w in positive_words if w in prompt_lower)

            if neg_count > pos_count:
                response = {"sentiment": "Negative"}
            elif pos_count > neg_count:
                response = {"sentiment": "Positive"}
            else:
                response = {"sentiment": "Neutral"}

        elif "priority classification specialist" in prompt_lower:
            urgent_words = ["urgent", "asap", "immediately", "critical", "emergency",
                            "twice", "duplicate", "not responding", "escalate"]
            if any(w in prompt_lower for w in urgent_words):
                response = {"priority": "High"}
            else:
                response = {"priority": "Medium"}

        elif "category classification specialist" in prompt_lower:
            if any(w in prompt_lower for w in ["payment", "billing", "charge", "deducted", "refund", "invoice"]):
                response = {"category": "Billing"}
            elif any(w in prompt_lower for w in ["ship", "deliver", "tracking", "package"]):
                response = {"category": "Shipping"}
            elif any(w in prompt_lower for w in ["bug", "crash", "error", "technical", "login", "password"]):
                response = {"category": "Technical"}
            elif any(w in prompt_lower for w in ["account", "profile", "subscription"]):
                response = {"category": "Account"}
            else:
                response = {"category": "General"}

        elif "resolution specialist" in prompt_lower:
            if any(w in prompt_lower for w in ["payment", "billing", "charge", "deducted", "refund"]):
                response = {"recommended_team": "Payments Team"}
            elif any(w in prompt_lower for w in ["ship", "deliver", "tracking"]):
                response = {"recommended_team": "Logistics Team"}
            elif any(w in prompt_lower for w in ["bug", "crash", "technical", "login"]):
                response = {"recommended_team": "Technical Support Team"}
            else:
                response = {"recommended_team": "General Support Team"}

        elif "summary" in prompt_lower or "write a brief" in prompt_lower:
            response = {"summary": "Customer ticket analyzed and categorized for appropriate team routing."}

        else:
            response = {"result": "Mock response - configure GEMINI_API_KEY for live results"}

        return {
            "response": response,
            "tokens_used": input_tokens + output_tokens,
            "estimated": True,
            "input_length": len(prompt),
        }
