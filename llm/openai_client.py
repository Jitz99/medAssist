from openai import OpenAI
from llm.base import LLMClient
from config import OPENAI_API_KEY, DEFAULT_MODEL, TEMPERATURE

class OpenAIClient(LLMClient):
    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY)

    def generate(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=TEMPERATURE,
        )
        return response.choices[0].message.content
