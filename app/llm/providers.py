from app.llm.base import LLMProvider

class MockLLMProvider(LLMProvider):
    """
    A mock provider for testing or when no API keys are configured.
    """
    async def generate_response(self, prompt: str) -> str:
        # A very basic mock parsing just to show functionality.
        return f"[MOCK LLM] Based on the data provided, the vendors are solid candidates. Detailed summary generated from prompt context."

class OpenAILLMProvider(LLMProvider):
    def __init__(self, api_key: str):
        import openai
        self.client = openai.AsyncOpenAI(api_key=api_key)
        
    async def generate_response(self, prompt: str) -> str:
        response = await self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful assistant that summarizes vendor data."},
                {"role": "user", "content": prompt}
            ]
        )
        return response.choices[0].message.content

# Similar implementations could be added for GeminiProvider, ClaudeProvider, etc.
