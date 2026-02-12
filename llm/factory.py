from llm.openai_client import OpenAIClient
from llm.gemini_client import GeminiClient
from config import DEFAULT_PROVIDER

def get_llm_client(provider: str = DEFAULT_PROVIDER):
    if provider == "openai":
        return OpenAIClient()
    elif provider == "gemini":
        return GeminiClient()
    else:
        raise ValueError("Unsupported LLM provider")
