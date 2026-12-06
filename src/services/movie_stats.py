from fastapi import  HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from src.db.models import MovieTable
import re
from src.services.embedding_service import EmbeddingService


class MovieStatsService:
    def __init__(self, db: Session):
        self.db = db
        self.embedder = EmbeddingService()

    def get_all_movies(self) -> List[MovieTable]:
        return self.db.query(MovieTable).all()

    def get_all_movies_stub(self) -> List[int]:
        # Return a list of IDs for movies with placeholder plots
        movies = self.db.query(MovieTable.id).filter(MovieTable.plot.ilike("%this article%")).order_by(MovieTable.year).all()
        return [movie.id for movie in movies]
    
    def update_movie_plot_embedding(self, id: int):
        try:
            movie = self.db.query(MovieTable).filter(MovieTable.id==id).first()
            if not movie:
                raise ValueError(f"Movie with ID '{id}' not found")
            movie_plot = movie.plot
            replaced_plot = re.sub(r"^This artic.*?\n", "",movie_plot, flags=re.DOTALL)
            movie.plot = replaced_plot

            # Regenerate embedding after plot update
            text_to_embed = f"{movie.title} {movie.plot} {movie.genre} {movie.language}"
            new_embedding = self.embedder.generate_embedding(text_to_embed)
            movie.embedding = new_embedding # Assign the list of floats

            self.db.commit()
            return movie
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e) )


# batch find movies by ids and update their plot and embedding
    def batch_update_movie_plot_embeddings(self, ids: List[int]) -> List[MovieTable]:
        movies = self.db.query(MovieTable).filter(MovieTable.id.in_(ids)).all()
        if not movies:
            return []

        updated_movies = []
        for movie in movies:
            initial_plot = movie.plot
            cleaned_plot = re.sub(r"^This artic.*?\n", "", initial_plot, flags=re.DOTALL)
            
            # Only update if plot actually changed
            if cleaned_plot != initial_plot:
                movie.plot = cleaned_plot

                # Regenerate embedding after plot update
                text_to_embed = f"{movie.title} {movie.plot} {movie.genre} {movie.language}"
                new_embedding = self.embedder.generate_embedding(text_to_embed)
                movie.embedding = new_embedding # Assign the list of floats
                updated_movies.append(movie)
            else:
                updated_movies.append(movie) # Include unchanged movies in the return list

        self.db.commit()
        return updated_movies

