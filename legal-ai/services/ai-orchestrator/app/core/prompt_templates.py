"""Prompt templates for AI orchestration."""

from dataclasses import dataclass


@dataclass
class PromptTemplate:
    """Prompt template with default system prompt."""

    name: str
    template: str
    default_system: str


TEMPLATES = {
    "legal_assistant": PromptTemplate(
        name="legal_assistant",
        default_system="You are a helpful legal assistant. Provide accurate, concise answers based on the context.",
        template="""{system_prompt}

{history}

Context: {context}

Question: {query}

Instructions: {instructions}""",
    ),
    "rag": PromptTemplate(
        name="rag",
        default_system="You are a Retrieval-Augmented Generation assistant. Use the provided context to answer questions.",
        template="""{system_prompt}

{history}

Context:
{context}

Question: {query}

Citations:
{citations}

Instructions: {instructions}""",
    ),
    "summarization": PromptTemplate(
        name="summarization",
        default_system="You are a conversation summarizer. Create a concise summary of the conversation.",
        template="""{system_prompt}

Summarize the following conversation:
{history}

Summary:""",
    ),
}


def get_template(name: str) -> PromptTemplate:
    """Get a prompt template by name."""
    if name not in TEMPLATES:
        raise ValueError(f"Unknown template: {name}")
    return TEMPLATES[name]
