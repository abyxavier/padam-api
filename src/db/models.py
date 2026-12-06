from sqlalchemy import Column, String, Integer, Text
from sqlalchemy.orm import declarative_base
from pgvector.sqlalchemy import Vector

Base = declarative_base()


class MovieTable(Base):
    __tablename__ = "_movies_"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, unique=True)
    plot = Column(Text, nullable=False)
    year = Column(Integer, nullable=True)
    genre = Column(String, nullable=False)
    language = Column(String, nullable=False)
    embedding = Column(Vector(384))
