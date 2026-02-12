from typing import Optional, Dict
from pipelines.langgraph_pipeline import run_langgraph
from constants import MEDICAL_DISCLAIMER, DATA_DISCLAIMER


def extract_report_text(file) -> str:
    """
    Placeholder for OCR / file parsing.
    Matches TS behavior: rely on file if text input is empty.
    """
    if not file:
        return ""
    return "Parsed medical report text from file (mock)"


def analyze_report(
    file,
    text_input: str,
    demographics: Dict[str, str],
    provider: str
) -> Dict:
    """
    Evaluator–Optimizer medical report analysis
    Mirrors analyzeMedicalReport() in TS code.
    """

    report_text = text_input or extract_report_text(file)

    demographics_str = f"""
Patient Demographics:
Age: {demographics.get("age", "Not specified")}
Height: {demographics.get("height", "Not specified")}
Weight: {demographics.get("weight", "Not specified")}
Gender: {demographics.get("gender", "Not specified")}
"""

    prompt = f"""
You are a medical data analyst.

Analyze the following medical report content.
Extract key findings and provide interpretation
based on patient demographics.

{demographics_str}

Medical Report Content:
{report_text}

OUTPUT REQUIREMENTS:
- summary
- normal results
- abnormal results
- interpretation
- MUST include medical and data disclaimers
"""

    final_output = run_langgraph(prompt, provider)

    # --- Evaluator fallback (safety net like TS code) ---
    if MEDICAL_DISCLAIMER not in final_output:
        final_output += f"\n\n{MEDICAL_DISCLAIMER}\n{DATA_DISCLAIMER}"

    return {
        "analysis": final_output,
        "disclaimers": [MEDICAL_DISCLAIMER, DATA_DISCLAIMER]
    }
