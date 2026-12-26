"""One place to switch LLM providers: set LLM_PROVIDER in .env."""
import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()

# provider -> (LangChain provider name, default model). Override the model with LLM_MODEL.
PROVIDERS = {
    "groq": ("groq", "openai/gpt-oss-120b"),
    "anthropic": ("anthropic", "claude-haiku-5-5"),
    "openai": ("openai", "gpt-4o-mini"),
    "gemini": ("google_genai", "gemini-2.5-flash"),
}


def get_llm():
    name = os.getenv("LLM_PROVIDER", "groq").lower()
    if name not in PROVIDERS:
        raise ValueError(f"LLM_PROVIDER must be one of {list(PROVIDERS)}, got {name!r}")
    provider, default_model = PROVIDERS[name]
    return init_chat_model(os.getenv("LLM_MODEL") or default_model, model_provider=provider)
