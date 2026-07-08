"""AI Orchestrator configuration settings."""

import os
from typing import Any

from pydantic import Field
from pydantic_settings import BaseSettings


class ServiceConfig(BaseSettings):
    """Service configuration."""

    name: str = "ai-orchestrator"
    version: str = "0.1.0"
    host: str = "0.0.0.0"
    port: int = 8002
    debug: bool = False


class LLMConfig(BaseSettings):
    """LLM provider configuration."""

    default_provider: str = "gemini"
    max_context_tokens: int = 8192
    temperature: float = 0.7
    max_retries: int = 3


class GeminiConfig(BaseSettings):
    """Gemini configuration."""

    api_key: str = Field(default=os.getenv("GEMINI_API_KEY", ""))
    model: str = "gemini-1.5-flash"


class OllamaConfig(BaseSettings):
    """Ollama configuration."""

    url: str = Field(default=os.getenv("OLLAMA_URL", "http://localhost:11434"))
    model: str = "llama3.1"


class ClaudeConfig(BaseSettings):
    """Claude configuration (future)."""

    api_key: str = Field(default=os.getenv("CLAUDE_API_KEY", ""))
    model: str = "claude-3-sonnet-20240229"


class OpenAIConfig(BaseSettings):
    """OpenAI configuration (future)."""

    api_key: str = Field(default=os.getenv("OPENAI_API_KEY", ""))
    model: str = "gpt-4"


class Settings(BaseSettings):
    """Main settings class for AI Orchestrator."""

    service: ServiceConfig = ServiceConfig()
    llm: LLMConfig = LLMConfig()
    gemini: GeminiConfig = GeminiConfig()
    ollama: OllamaConfig = OllamaConfig()
    claude: ClaudeConfig = ClaudeConfig()
    openai: OpenAIConfig = OpenAIConfig()
    redis_url: str = Field(default=os.getenv("REDIS_URL", "redis://localhost:6379"))

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        env_nested_delimiter = "__"