from typing import List, Dict
from pipelines.langgraph_pipeline import run_langgraph
from constants import MEDICAL_DISCLAIMER, DATA_DISCLAIMER


def triage(
    history: List[Dict],
    user_message: str,
    provider: str
) -> Dict:
    """
    Symptom triage state-machine logic.
    Mirrors chatWithTriage() from TS code.
    """

    system_prompt = """
You are an expert AI medical triage assistant.

STATE MACHINE:
1. questioning → ask ONE relevant follow-up question
2. ask_location → request user's city
3. recommendation → identify specialist + city ONLY

RULES:
- Max 3–4 questions total
- Do NOT diagnose
- Do NOT list doctors
- Output JSON-compatible structure
"""

    conversation_context = "\n".join(
        f"{h['role']}: {h['text']}" for h in history
    )

    prompt = f"""
{system_prompt}

CHAT HISTORY:
{conversation_context}

USER MESSAGE:
{user_message}

Return:
- responseText
- stage (questioning | ask_location | recommendation)
- specialist (if known)
- extractedCity (if known)
"""

    response = run_langgraph(prompt, provider)

    return {
        "response": response,
        "disclaimers": [MEDICAL_DISCLAIMER]
    }
