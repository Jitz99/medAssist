from agents.generator import generator_agent
from agents.evaluator import evaluator_agent
from agents.optimizer import optimizer_agent

def run_pipeline(task_prompt: str, provider: str):
    draft = generator_agent(task_prompt, provider)
    feedback = evaluator_agent(draft, provider)
    final = optimizer_agent(draft, feedback, provider)
    return final

class Pipeline:
    def __init__(self, llm):
        self.llm = llm

    def run(self, history: list):
        draft = generator_agent(self.llm, history)
        feedback = evaluator_agent(self.llm, draft)
        final = optimizer_agent(self.llm, draft, feedback)
        return final


