from sqlalchemy import Column, Integer, String, Text
from app.models.base import Base

class SyllabusItem(Base):
    __tablename__ = "syllabus_items"

    id = Column(Integer, primary_key=True, index=True)
    
    # E.g., "Prelims", "Mains"
    exam_phase = Column(String(50), index=True, nullable=False)
    
    # E.g., "GS1", "CSAT", "Optional Paper 1"
    paper = Column(String(50), index=True, nullable=False)
    
    # E.g., "History", "Geography", "Polity"
    subject = Column(String(100), index=True, nullable=False)
    
    # E.g., "Indian Heritage and Culture"
    topic = Column(String(255), nullable=False)
    
    # Detailed UPSC syllabus text
    description = Column(Text, nullable=True)