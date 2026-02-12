from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config import DATABASE_URL
from .models import Base, ChatMessage

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base.metadata.create_all(bind=engine)

class SQLiteStore:
    def save(self, session_id, role, content, provider):
        db = SessionLocal()
        db.add(ChatMessage(
            session_id=session_id,
            role=role,
            content=content,
            provider=provider
        ))
        db.commit()
        db.close()

    def get_history(self, session_id):
        db = SessionLocal()
        messages = db.query(ChatMessage)\
            .filter(ChatMessage.session_id == session_id)\
            .order_by(ChatMessage.created_at).all()
        db.close()

        return [
            {"role": m.role, "content": m.content}
            for m in messages
        ]
