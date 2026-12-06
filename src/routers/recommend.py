from fastapi import APIRouter, HTTPException, status
from src.schemas.models import RecommendationRequest, RecommendationResult, MovieStats
from src.db.session import get_db
from src.services.recommendation import MovieRecommendationService
from src.services.explanation_service import ExplanationService

recommend_router = APIRouter(prefix="/api/v1/recommend", tags=["Recommend"])


@recommend_router.post(
    "/",
    status_code=status.HTTP_200_OK,
    response_model=RecommendationResult,
    summary="Recommend movies based on the input movie name. Type in the movie name directly with correct alphabet",
    description='Recommend Related Movies with given input movie eg: \n{"movie": "Dune"}',
)
def recommend(request: RecommendationRequest):
    try:
        with get_db() as db:
            explanation = ExplanationService()
            recommend_service = MovieRecommendationService(db, explanation)
            return recommend_service.recommend(request.movie)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )
