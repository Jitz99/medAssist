from llm.factory import get_llm_client

def evaluator_agent(llm, draft: str):
    prompt = f"""
You are a strict medical safety reviewer.

Check for:
1. Unsafe advice
2. Medical hallucinations
3. Overconfidence
4. Missing disclaimers
5. Ambiguous wording

Return:
- Bullet-point improvement instructions only.
- If safe, return: "SAFE"
    
DRAFT:
{draft}
"""
    return llm.generate(prompt)

