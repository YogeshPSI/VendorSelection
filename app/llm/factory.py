from app.llm.base import LLMProvider
from app.llm.providers import MockLLMProvider, OpenAILLMProvider
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class LLMFactory:
    @staticmethod
    def get_provider() -> LLMProvider:
        """
        Returns the appropriate LLM provider based on configuration.
        """
        if settings.OPENAI_API_KEY:
            logger.info("Using OpenAI Provider")
            return OpenAILLMProvider(api_key=settings.OPENAI_API_KEY)
        # Add conditions for GEMINI_API_KEY, ANTHROPIC_API_KEY, etc.
        
        logger.warning("No LLM API keys found, falling back to MockLLMProvider")
        return MockLLMProvider()
