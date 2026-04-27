from sqlalchemy import Column, String, Integer, Boolean, ForeignKey, Text, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.sql import func
import uuid

Base = declarative_base()

class Document(Base):
    __tablename__ = "documents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    nodes = relationship("TextNode", back_populates="document", cascade="all, delete-orphan")

class TextNode(Base):
    __tablename__ = "text_nodes"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=False)
    
    node_type = Column(String(50), nullable=False) # heading, paragraph, blockquote, reference
    content = Column(Text, nullable=False)
    
    # Metadata campos normalizados
    heading_level = Column(Integer, nullable=True)
    has_citation = Column(Boolean, default=False)
    citation_type = Column(String(50), nullable=True) # parenthetical, narrative
    authors = Column(JSON, nullable=True)
    year = Column(String(10), nullable=True)
    
    document = relationship("Document", back_populates="nodes")
