from dataclasses import dataclass, field
from uuid import uuid4

from app.schemas.challenge import (
    ChallengeCreateRequest,
    ChallengeCreateResponse,
    HiddenIssue,
    RefactorSubmissionRequest,
    RefactorSubmissionResponse,
    ReviewAnswerRequest,
    ReviewAnswerResponse,
)
from app.services.ai_service import ai_service


class ChallengeNotFoundError(Exception):
    pass


class ReviewAnswerNotFoundError(Exception):
    pass


@dataclass
class StoredChallenge:
    scenario: str
    original_code: str
    hidden_issues: list[HiddenIssue]
    model_review: str
    model_refactor_policy: str
    review_answers: dict[str, str] = field(default_factory=dict)


class ChallengeService:
    def __init__(self) -> None:
        self._challenges: dict[str, StoredChallenge] = {}

    def create_challenge(self, request: ChallengeCreateRequest) -> ChallengeCreateResponse:
        generated = ai_service.generate_challenge(request)
        challenge_id = str(uuid4())

        self._challenges[challenge_id] = StoredChallenge(
            scenario=str(generated["scenario"]),
            original_code=str(generated["original_code"]),
            hidden_issues=list(generated["hidden_issues"]),
            model_review=str(generated["model_review"]),
            model_refactor_policy=str(generated["model_refactor_policy"]),
        )

        return ChallengeCreateResponse(
            challenge_id=challenge_id,
            scenario=self._challenges[challenge_id].scenario,
            original_code=self._challenges[challenge_id].original_code,
        )

    def submit_review_answer(self, challenge_id: str, request: ReviewAnswerRequest) -> ReviewAnswerResponse:
        challenge = self._get_challenge(challenge_id)
        answer_id = str(uuid4())
        challenge.review_answers[answer_id] = request.review_text
        feedback = ai_service.review_answer(request.review_text, challenge.hidden_issues)

        return ReviewAnswerResponse(answer_id=answer_id, feedback=feedback)

    def submit_refactor(self, challenge_id: str, request: RefactorSubmissionRequest) -> RefactorSubmissionResponse:
        challenge = self._get_challenge(challenge_id)
        if request.answer_id not in challenge.review_answers:
            raise ReviewAnswerNotFoundError("Review answer was not found for this challenge.")

        score, evaluation = ai_service.evaluate_refactor(request.refactored_code)

        return RefactorSubmissionResponse(
            submission_id=str(uuid4()),
            score=score,
            evaluation=evaluation,
        )

    def _get_challenge(self, challenge_id: str) -> StoredChallenge:
        challenge = self._challenges.get(challenge_id)
        if challenge is None:
            raise ChallengeNotFoundError("Challenge was not found.")
        return challenge


challenge_service = ChallengeService()
