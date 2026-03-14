"""Tag model for categorizing sessions."""
from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from ..database import Base


class Tag(Base):
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, index=True, nullable=False)
    color = Column(String(7), default="#6366f1")  # hex color
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # None = global tag
