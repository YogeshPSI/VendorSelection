from abc import ABC, abstractmethod

class LLMProvider(ABC):
    """
    Abstract Base Class for LLM Providers.
    """
    @abstractmethod
    async def generate_response(self, prompt: str) -> str:
        """
        Generate a text response based on the given prompt.
        """
        pass
