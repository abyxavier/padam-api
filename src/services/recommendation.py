from sqlalchemy.orm import Session
from sqlalchemy import func,select
from src.db.models import MovieTable
from src.schemas.models import RecommendationResult, RecommendedMovie
from src.services.explanation_service import ExplanationService


class MovieRecommendationService:
    def __init__(self, db: Session, explanation_service: ExplanationService):
        self.db = db
        self.explanation_service = explanation_service

    def recommend(self, title: str) -> RecommendationResult:
        # Fetch the movie matching the title (case-insensitive)
        input_movie = (
            self.db.query(MovieTable)
            .filter(func.lower(MovieTable.title) == title.lower())
            .first()
        )
        if not input_movie:
            raise ValueError(f"Movie '{title}' not found")

        # Query database directly using pgvector cosine_distance
        # Filter out the input movie itself, order by cosine distance, and limit to 5
        similar_movies = (
            self.db.query(MovieTable)
            .filter(MovieTable.id != input_movie.id)
            .order_by(MovieTable.embedding.cosine_distance(input_movie.embedding))
            .limit(5)
            .all()
        )

        movie_list = []
        for movie in similar_movies:
            reason = self.explanation_service.explain_reason(input_movie, movie, 0.0)
            movie_list.append(
                RecommendedMovie(
                    movie=movie.title,
                    reason=reason,
                )
            )

        return RecommendationResult(movie_list=movie_list)
