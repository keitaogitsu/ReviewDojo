from datetime import datetime
from uuid import uuid4

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


def new_uuid() -> str:
    return str(uuid4())


class ReviewChallenge(Base):
    __tablename__ = "review_challenges"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_uuid)
    user_id: Mapped[str | None] = mapped_column(String, nullable=True)
    language: Mapped[str] = mapped_column(String(32))
    difficulty: Mapped[str] = mapped_column(String(32))
    focus_area: Mapped[str] = mapped_column(String(64))
    code_length: Mapped[str] = mapped_column(String(32))
    scenario: Mapped[str] = mapped_column(Text)
    original_code: Mapped[str] = mapped_column(Text)
    hidden_issues: Mapped[list[dict]] = mapped_column(JSON)
    model_review: Mapped[str] = mapped_column(Text)
    model_refactor_policy: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class ReviewAnswer(Base):
    __tablename__ = "review_answers"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_uuid)
    user_id: Mapped[str | None] = mapped_column(String, nullable=True)
    challenge_id: Mapped[str] = mapped_column(ForeignKey("review_challenges.id"))
    review_text: Mapped[str] = mapped_column(Text)
    feedback: Mapped[dict] = mapped_column(JSON)
    score_issue_detection: Mapped[int] = mapped_column(Integer)
    score_explanation: Mapped[int] = mapped_column(Integer)
    score_suggestion: Mapped[int] = mapped_column(Integer)
    score_practicality: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class RefactorSubmission(Base):
    __tablename__ = "refactor_submissions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_uuid)
    user_id: Mapped[str | None] = mapped_column(String, nullable=True)
    challenge_id: Mapped[str] = mapped_column(ForeignKey("review_challenges.id"))
    answer_id: Mapped[str] = mapped_column(ForeignKey("review_answers.id"))
    refactored_code: Mapped[str] = mapped_column(Text)
    evaluation: Mapped[dict] = mapped_column(JSON)
    score: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
