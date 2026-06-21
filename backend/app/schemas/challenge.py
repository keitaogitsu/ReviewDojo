from typing import Literal

from pydantic import BaseModel, Field

Language = Literal["typescript", "javascript", "python"]
Difficulty = Literal["beginner", "intermediate", "advanced"]
FocusArea = Literal["readability", "bug", "design", "performance"]
CodeLength = Literal["short", "medium", "long"]
Severity = Literal["low", "medium", "high"]


class HiddenIssue(BaseModel):
    title: str
    description: str
    severity: Severity
    suggestion: str


class ChallengeCreateRequest(BaseModel):
    language: Language = "typescript"
    difficulty: Difficulty = "beginner"
    focus_area: FocusArea = "readability"
    code_length: CodeLength = "short"


class ChallengeCreateResponse(BaseModel):
    challenge_id: str
    scenario: str
    original_code: str


class ReviewAnswerRequest(BaseModel):
    review_text: str = Field(min_length=20, max_length=4000)


class ReviewScores(BaseModel):
    issue_detection: int = Field(ge=0, le=100)
    explanation: int = Field(ge=0, le=100)
    suggestion: int = Field(ge=0, le=100)
    practicality: int = Field(ge=0, le=100)


class ReviewFeedback(BaseModel):
    summary: str
    found_points: list[str]
    missed_points: list[str]
    practical_comment_examples: list[str]
    scores: ReviewScores


class ReviewAnswerResponse(BaseModel):
    answer_id: str
    feedback: ReviewFeedback


class RefactorSubmissionRequest(BaseModel):
    answer_id: str
    refactored_code: str = Field(min_length=20, max_length=8000)


class RefactorEvaluation(BaseModel):
    summary: str
    good_points: list[str]
    improvement_points: list[str]
    model_code: str


class RefactorSubmissionResponse(BaseModel):
    submission_id: str
    score: int = Field(ge=0, le=100)
    evaluation: RefactorEvaluation


class ErrorBody(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorBody
