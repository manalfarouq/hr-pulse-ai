from sqlalchemy import Column, Integer, String, Text

from .base import Base


class Job(Base):
    __tablename__ = "jobs"
    id = Column(Integer, primary_key=True, index=True)
    job_title = Column(String(255), nullable=False)
    skills_extracted = Column(Text, nullable=False)  # liste JSON
