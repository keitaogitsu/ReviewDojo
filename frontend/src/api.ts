const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export type Challenge = {
  challenge_id: string;
  scenario: string;
  original_code: string;
};

export type ReviewFeedback = {
  summary: string;
  found_points: string[];
  missed_points: string[];
  practical_comment_examples: string[];
  scores: {
    issue_detection: number;
    explanation: number;
    suggestion: number;
    practicality: number;
  };
};

export type ReviewAnswer = {
  answer_id: string;
  feedback: ReviewFeedback;
};

export type RefactorResult = {
  submission_id: string;
  score: number;
  evaluation: {
    summary: string;
    good_points: string[];
    improvement_points: string[];
    model_code: string;
  };
};

async function requestJson<T>(path: string, body: unknown): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  if (!response.ok) {
    const errorBody = await response.json().catch(() => null);
    const message =
      errorBody?.error?.message ??
      errorBody?.detail?.message ??
      errorBody?.detail?.error?.message ??
      "API request failed.";
    throw new Error(message);
  }

  return response.json() as Promise<T>;
}

export function createChallenge(): Promise<Challenge> {
  return requestJson<Challenge>("/api/challenges", {
    language: "typescript",
    difficulty: "beginner",
    focus_area: "readability",
    code_length: "short",
  });
}

export function submitReview(challengeId: string, reviewText: string): Promise<ReviewAnswer> {
  return requestJson<ReviewAnswer>(`/api/challenges/${challengeId}/review-answers`, {
    review_text: reviewText,
  });
}

export function submitRefactor(
  challengeId: string,
  answerId: string,
  refactoredCode: string,
): Promise<RefactorResult> {
  return requestJson<RefactorResult>(`/api/challenges/${challengeId}/refactor-submissions`, {
    answer_id: answerId,
    refactored_code: refactoredCode,
  });
}
