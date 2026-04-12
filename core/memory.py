from sqlalchemy import create_engine, Column, Integer, String, DateTime, text
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime

Base = declarative_base()

class Message(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True)
    role = Column(String)
    content = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)

class Session_Summary(Base):
    __tablename__ = "sessions"
    id = Column(Integer, primary_key=True)
    summary = Column(String, nullable=False)
    created_at = Column(String, default=lambda: datetime.utcnow().isoformat())

engine = create_engine("sqlite:///memory.db")
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

def save_message(role: str, content: str):
    session = Session()
    session.add(Message(role=role, content=content))
    session.commit()
    session.close()

def get_history(limit: int = 10):
    session = Session()
    messages = session.query(Message).order_by(Message.id.desc()).limit(limit).all()
    session.close()
    return list(reversed(messages))

def clear_history():
    session = Session()
    session.execute(text("DELETE FROM messages"))
    session.commit()
    session.close()

def save_session_summary(summary: str):
    session = Session()
    session.add(Session_Summary(summary=summary))
    session.commit()
    session.close()

def get_all_summaries() -> list[dict]:
    session = Session()
    rows = session.query(Session_Summary).order_by(Session_Summary.id.desc()).all()
    session.close()
    return [{"id": r.id, "summary": r.summary, "created_at": r.created_at} for r in rows]

def clear_all_summaries():
    session = Session()
    session.execute(text("DELETE FROM sessions"))
    session.commit()
    session.close()