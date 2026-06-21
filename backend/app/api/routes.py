from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from app.schemas.challenge import (
    ChallengeCreateRequest,
    ChallengeCreateResponse,
    ErrorResponse,
    RefactorSubmissionRequest,
    RefactorSubmissionResponse,
    ReviewAnswerRequest,
    ReviewAnswerResponse,
)
from app.services.challenge_service import ChallengeNotFoundError, ReviewAnswerNotFoundError, challenge_service

router = APIRouter()


@router.post(
    "/challenges",
    response_model=ChallengeCreateResponse,
    responses={422: {"model": ErrorResponse}},
)
def create_challenge(payload: ChallengeCreateRequest) -> ChallengeCreateResponse:
    return challenge_service.create_challenge(payload)


@router.post(
    "/challenges/{challenge_id}/review-answers",
    response_model=ReviewAnswerResponse,
    responses={404: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
def submit_review_answer(challenge_id: str, payload: ReviewAnswerRequest) -> ReviewAnswerResponse | JSONResponse:
    try:
        return challenge_service.submit_review_answer(challenge_id, payload)
    except ChallengeNotFoundError as exc:
        return error_response(status.HTTP_404_NOT_FOUND, "CHALLENGE_NOT_FOUND", str(exc))


@router.post(
    "/challenges/{challenge_id}/refactor-submissions",
    response_model=RefactorSubmissionResponse,
    responses={404: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
def submit_refactor(challenge_id: str, payload: RefactorSubmissionRequest) -> RefactorSubmissionResponse | JSONResponse:
    try:
        return challenge_service.submit_refactor(challenge_id, payload)
    except ChallengeNotFoundError as exc:
        return error_response(status.HTTP_404_NOT_FOUND, "CHALLENGE_NOT_FOUND", str(exc))
    except ReviewAnswerNotFoundError as exc:
        return error_response(status.HTTP_404_NOT_FOUND, "ANSWER_NOT_FOUND", str(exc))


def error_response(status_code: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"error": {"code": code, "message": message}})
