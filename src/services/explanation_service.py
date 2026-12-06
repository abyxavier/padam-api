from typing import Any


class ExplanationService:
    def explain_reason(
        self,
        input_movie: Any,
        recommended_movie: Any,
        similarity_score: float,
    ) -> str:
        return (
            f"Because you liked '{input_movie.title}', "
            f"'{recommended_movie.title}' shares similar themes and tone."
        )
