from pydantic import BaseModel, Field
from typing import List, Optional


class Movie(BaseModel):
    id: Optional[int] = None
    title: str
    plot: str
    year: Optional[int] = None
    genre: Optional[str] = None
    language: Optional[str] = None
    embedding: Optional[list[float]] = None


class MovieStats(BaseModel):
    id: int
    title: str
    plot: str
    genre: Optional[str] = None
    language: Optional[str] = None


class RecommendedMovie(BaseModel):
    movie: str = Field(..., example="Dune")
    reason: str = Field(..., example="Because you liked 'Dune'")


class RecommendationRequest(BaseModel):
    movie: str = Field(..., example="Dune")


class RecommendationResult(BaseModel):
    movie_list: List[RecommendedMovie]


class MovieRefreshRequest(BaseModel):
    ids: List[int]
