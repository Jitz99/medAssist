import google.generativeai as genai
from llm.base import LLMClient
from config import GEMINI_API_KEY

genai.configure(api_key=GEMINI_API_KEY)

class GeminiClient(LLMClient):
    def __init__(self):
        self.model = genai.GenerativeModel("gemini-pro")

    def generate(self, prompt: str) -> str:
        print('Gemini Response called')
        response = self.model.generate_content(prompt)
        print('Gemini response generated')
        return response.text
