import os
from dotenv import load_dotenv

DEFAULT_PROVIDER = "openai"   # or "gemini"
DEFAULT_MODEL = "gpt-4o-mini"
load_dotenv()


OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

DEFAULT_PROVIDER = os.getenv("DEFAULT_PROVIDER", "openai")
DATABASE_URL = "sqlite:///./chat.db"
TEMPERATURE = 0.2
