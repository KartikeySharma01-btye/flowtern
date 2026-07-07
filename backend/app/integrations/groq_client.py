"""
Groq API client — replaces Claude/Anthropic for LLM inference.
Uses llama-3.3-70b-versatile model which is fast and free-tier friendly.
"""
from groq import Groq
from app.core.config import settings


def call_groq(prompt: str, max_tokens: int = 500) -> tuple[str, int]:
    """
    Call Groq API with a prompt.
    Returns (response_text, tokens_used).
    """
    if not settings.GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY not set in .env")

    client = Groq(api_key=settings.GROQ_API_KEY)

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=max_tokens,
        temperature=0.7,
    )

    text = completion.choices[0].message.content
    tokens = completion.usage.total_tokens
    return text, tokens
