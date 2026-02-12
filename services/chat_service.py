from llm.factory import get_llm_client
from storage.sqlite_store import SQLiteStore
from pipelines.evaluator_optimizer import run_pipeline,Pipeline

class ChatService:
    def __init__(self, provider):
        self.provider = provider
        self.llm = get_llm_client(provider)
        self.store = SQLiteStore()
        self.pipeline = Pipeline(self.llm,provider)

    def chat(self, session_id, user_message):
        self.store.save(session_id, "user", user_message, self.provider)

        history = self.store.get_history(session_id)
        try:
            response = self.pipeline.run(history,)
        except Exception as e:
            print("Error:", e)

        self.store.save(session_id, "assistant", response, self.provider)

        return response
    

