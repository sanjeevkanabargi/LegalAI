"""AI Orchestrator service main module."""

from contextlib import asynccontextmanager
from typing import Any

from app.config import settings
from app.core.citation import format_citation_string, generate_citations
from app.core.context import ContextManager
from app.core.conversation_memory import ConversationMemory
from app.core.guardrails import apply_guardrails
from app.core.hallucination import detect_hallucinations
from app.core.llm_providers import get_llm_provider
from app.core.prompt_builder import build_prompt
from app.core.retriever import retrieve_context
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from loguru import logger
from pydantic import BaseModel


class ChatRequest(BaseModel):
    query: str
    conversation_id: str | None = None
    provider: str | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown."""
    logger.info(f"Starting {settings.service.name} v{settings.service.version}")

    # Initialize components
    global llm_provider, conversation_memory, context_manager
    llm_provider = get_llm_provider(
        settings.llm.default_provider,
        api_key=settings.gemini.api_key,
        model=settings.gemini.model,
    )
    conversation_memory = ConversationMemory(settings.redis_url)
    context_manager = ContextManager(settings.llm.max_context_tokens)

    yield
    logger.info(f"Shutting down {settings.service.name}")


app = FastAPI(
    title="LegalAI AI Orchestrator",
    description="AI model routing and coordination service for legal workflows",
    version=settings.service.version,
    lifespan=lifespan,
)

llm_provider = None
conversation_memory = None
context_manager = None


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok", "service": "ai-orchestrator"}


@app.post("/chat")
async def chat(request: ChatRequest) -> dict[str, Any]:
    """Chat endpoint - orchestrates the full RAG pipeline."""
    query = request.query
    conversation_id = request.conversation_id

    # Get conversation history
    history = []
    if conversation_id and conversation_memory:
        history = await conversation_memory.get_history(conversation_id)

    # Retrieve relevant context
    context_chunks = await retrieve_context(query)

    # Build optimized context window
    context = context_manager.build_context_window(history, context_chunks, query)

    # Build prompt
    prompt = build_prompt(
        query=query,
        context=context,
        conversation_history=history,
        instructions="Answer based on the provided context.",
    )

    # Generate response
    response = llm_provider.generate(prompt)

    # Apply guardrails
    guardrail_result = apply_guardrails(query, context, response)

    # Generate citations
    citations = generate_citations(context_chunks, response)

    # Check for hallucinations
    hallucination_check = detect_hallucinations(response, context_chunks)

    # Save to conversation memory
    if conversation_id and conversation_memory:
        await conversation_memory.save_message(conversation_id, "user", query)
        await conversation_memory.save_message(conversation_id, "assistant", response)

    return {
        "response": guardrail_result["response"],
        "citations": format_citation_string(citations),
        "hallucination_check": hallucination_check,
        "guardrails_applied": guardrail_result["guardrails_applied"],
    }


@app.post("/chat/stream")
async def chat_stream(request: ChatRequest) -> StreamingResponse:
    """Streaming chat endpoint."""
    query = request.query
    conversation_id = request.conversation_id

    async def stream_generator():
        # Get conversation history
        history = []
        if conversation_id:
            history = await conversation_memory.get_history(conversation_id)

        # Retrieve context
        context_chunks = await retrieve_context(query)

        # Build context window
        context = context_manager.build_context_window(history, context_chunks, query)

        # Build prompt
        prompt = build_prompt(
            query=query,
            context=context,
            conversation_history=history,
        )

        # Stream response
        async for chunk in llm_provider.generate_stream(prompt):
            yield f"{chunk}\n"

    return StreamingResponse(stream_generator(), media_type="text/plain")
