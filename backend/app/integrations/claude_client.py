import anthropic
from app.core.config import settings


def call_claude(prompt: str, max_tokens: int = 500) -> tuple[str, int]:
    """Returns (response_text, tokens_used)."""
    if not settings.ANTHROPIC_API_KEY:
        raise ValueError("ANTHROPIC_API_KEY not set in .env")

    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}],
    )
    text = message.content[0].text
    tokens = message.usage.input_tokens + message.usage.output_tokens
    return text, tokens
