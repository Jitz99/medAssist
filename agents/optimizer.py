from llm.factory import get_llm_client

def optimizer_agent(llm, draft: str, feedback: str):
    if feedback.strip() == "SAFE":
        return draft

    prompt = f"""
Improve the response using the feedback.

Keep:
- Safety-first tone
- Clarity
- Non-diagnostic language

FEEDBACK:
{feedback}

ORIGINAL:
{draft}
"""
    return llm.generate(prompt)

