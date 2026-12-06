from fastapi import APIRouter, HTTPException, status
from typing import List
from src.schemas.models import Movie, MovieStats, MovieRefreshRequest
from src.db.session import get_db
from src.services.movie_stats import MovieStatsService

movie_router = APIRouter(prefix="/api/v1/movies", tags=["ADMIn"])


# Movie Stats Route
@movie_router.get(
    "/stats",
    status_code=status.HTTP_200_OK,
    response_model=List[MovieStats],
    summary="Get all movie stats including language total count and genre that are available now",
    description="Get all movie stats including language total count and genre that are available now",
)
def get_all_movies():
    try:
        with get_db() as db:
            movie_stats_service = MovieStatsService(db)
            return movie_stats_service.get_all_movies()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )

#Admin level routes
# Returns all 175 movies with dirty plots — so you can browse them
@movie_router.get("/stub-movie",
                  status_code=status.HTTP_200_OK,
                  response_model=List[int],
    summary="Get all dirty-movies (without plot)",
    description="Get all dirty-movies (without plot) — so you can browse them",)
def get_all_movies_stub():
    try:
        with get_db() as db:
            movie_stats_service = MovieStatsService(db)
            return movie_stats_service.get_all_movies_stub()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )
        
# PATCH /api/v1/admin/movies/{id}/plot
# You call this with your written plot(may be later we need to update plot), it updates DB
@movie_router.patch(
    "/movies/{id}/refresh-plot",
    status_code=status.HTTP_200_OK,
    response_model=MovieStats,
    summary="Update the plot of a movie by its ID and regenerate its embedding",
    description="Update the plot of a movie by its ID and regenerate its embedding",
)
def update_movie_plot(id: int):
    try:
        with get_db() as db:
            movie_stats_service = MovieStatsService(db)
            updated_movie = movie_stats_service.update_movie_plot_embedding(id)
            return {
                "id": updated_movie.id,
                "title": updated_movie.title,
                "plot": updated_movie.plot,
                "genre": updated_movie.genre,
                "language": updated_movie.language,
            }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )

# PATCH /api/v1/admin/movies/batch/refresh-plots
# You call this with a list of movie IDs, it cleans their plots and regenerates their embeddings
@movie_router.patch(
    "/batch-refresh-plots",
    status_code=status.HTTP_200_OK,
    response_model=List[MovieStats],
    summary="Refresh plots and regenerate embeddings for a batch of movies",
    description="Takes a list of movie IDs, cleans their plots, and regenerates their embeddings in a batch.",
)
def batch_refresh_plots(request: MovieRefreshRequest):
    try:
        with get_db() as db:
            movie_stats_service = MovieStatsService(db)
            updated_movies = movie_stats_service.batch_update_movie_plot_embeddings(request.ids)
            
            # Manually serialize to avoid DetachedInstanceError
            serialized_movies = []
            for movie in updated_movies:
                serialized_movies.append({
                    "id": movie.id,
                    "title": movie.title,
                    "plot": movie.plot,
                    "genre": movie.genre,
                    "language": movie.language,
                })
            return serialized_movies
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )