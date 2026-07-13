"""LLM providers for Gemini, Ollama, Claude, and OpenAI."""

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from tenacity import retry, stop_after_attempt, wait_exponential


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> str:
        """Generate response from prompt."""
        pass

    @abstractmethod
    async def generate_stream(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> AsyncIterator[str]:
        """Stream response from prompt."""
        pass


class GeminiProvider(LLMProvider):
    """Google Gemini provider."""

    def __init__(self, api_key: str, model: str = "gemini-1.5-flash"):
        """Initialize Gemini provider."""
        self.api_key = api_key
        self.model = model

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> str:
        """Generate response from prompt."""
        import google.generativeai as genai

        genai.configure(api_key=self.api_key)
        model = genai.GenerativeModel(self.model)

        response = model.generate_content(
            prompt,
            generation_config={
                "temperature": temperature,
                "max_output_tokens": max_tokens,
            },
        )
        return response.text

    async def generate_stream(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> AsyncIterator[str]:
        """Stream response from prompt."""
        import google.generativeai as genai

        genai.configure(api_key=self.api_key)
        model = genai.GenerativeModel(self.model)

        response = await model.generate_content_async(
            prompt,
            generation_config={
                "temperature": temperature,
                "max_output_tokens": max_tokens,
            },
            stream=True,
        )

        async for chunk in response:
            yield chunk.text


class OllamaProvider(LLMProvider):
    """Ollama provider."""

    def __init__(self, url: str = "http://localhost:11434", model: str = "llama3.1"):
        """Initialize Ollama provider."""
        self.url = url
        self.model = model

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> str:
        """Generate response from prompt."""
        import httpx

        response = httpx.post(
            f"{self.url}/api/generate",
            json={
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": temperature, "num_predict": max_tokens},
            },
            timeout=60.0,
        )
        return response.json()["response"]

    async def generate_stream(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> AsyncIterator[str]:
        """Stream response from prompt."""
        import json

        import httpx

        async with httpx.AsyncClient() as client, client.stream(
            "POST",
            f"{self.url}/api/generate",
            json={
                "model": self.model,
                "prompt": prompt,
                "stream": True,
                "options": {"temperature": temperature, "num_predict": max_tokens},
            },
            timeout=60.0,
        ) as response:
            async for line in response.aiter_lines():
                if line:
                    try:
                        data = json.loads(line)
                        yield data.get("response", "")
                    except Exception:
                        yield line


class ClaudeProvider(LLMProvider):
    """Anthropic Claude provider (future)."""

    def __init__(self, api_key: str, model: str = "claude-3-sonnet-20240229"):
        """Initialize Claude provider."""
        self.api_key = api_key
        self.model = model

    def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> str:
        """Generate response from prompt - not implemented yet."""
        raise NotImplementedError("Claude support coming soon")

    async def generate_stream(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> AsyncIterator[str]:
        """Stream response - not implemented yet."""
        raise NotImplementedError("Claude support coming soon")


class OpenAIProvider(LLMProvider):
    """OpenAI provider (future)."""

    def __init__(self, api_key: str, model: str = "gpt-4"):
        """Initialize OpenAI provider."""
        self.api_key = api_key
        self.model = model

    def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> str:
        """Generate response - not implemented yet."""
        raise NotImplementedError("OpenAI support coming soon")

    async def generate_stream(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> AsyncIterator[str]:
        """Stream response - not implemented yet."""
        raise NotImplementedError("OpenAI support coming soon")


def get_llm_provider(provider_name: str, **kwargs) -> LLMProvider:
    """Get LLM provider by name."""
    providers = {
        "gemini": GeminiProvider,
        "ollama": OllamaProvider,
        "claude": ClaudeProvider,
        "openai": OpenAIProvider,
    }

    if provider_name not in providers:
        raise ValueError(f"Unknown provider: {provider_name}")

    return providers[provider_name](**kwargs)
