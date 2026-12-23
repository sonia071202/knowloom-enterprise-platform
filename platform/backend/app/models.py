from datetime import datetime, timezone
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
def utcnow(): return datetime.now(timezone.utc)
class User(Base):
    __tablename__="users"
    id: Mapped[int]=mapped_column(Integer,primary_key=True)
    email: Mapped[str]=mapped_column(String(255),unique=True,index=True)
    password_hash: Mapped[str]=mapped_column(String(255))
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)
    documents: Mapped[list["Document"]]=relationship(back_populates="owner",cascade="all, delete-orphan")
class Document(Base):
    __tablename__="documents"
    id: Mapped[int]=mapped_column(Integer,primary_key=True)
    owner_id: Mapped[int]=mapped_column(ForeignKey("users.id",ondelete="CASCADE"),index=True)
    filename: Mapped[str]=mapped_column(String(512))
    content_type: Mapped[str]=mapped_column(String(120))
    chunk_count: Mapped[int]=mapped_column(Integer,default=0)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)
    owner: Mapped[User]=relationship(back_populates="documents")
class ChatMessage(Base):
    __tablename__="chat_messages"
    id: Mapped[int]=mapped_column(Integer,primary_key=True)
    user_id: Mapped[int]=mapped_column(ForeignKey("users.id",ondelete="CASCADE"),index=True)
    role: Mapped[str]=mapped_column(String(20))
    content: Mapped[str]=mapped_column(Text)
    sources_json: Mapped[str]=mapped_column(Text,default="[]")
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)
