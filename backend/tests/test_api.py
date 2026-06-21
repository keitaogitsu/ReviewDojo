from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_learning_loop() -> None:
    challenge_response = client.post(
        "/api/challenges",
        json={
            "language": "typescript",
            "difficulty": "beginner",
            "focus_area": "readability",
            "code_length": "short",
        },
    )

    assert challenge_response.status_code == 200
    challenge = challenge_response.json()
    assert challenge["challenge_id"]
    assert "original_code" in challenge

    review_response = client.post(
        f"/api/challenges/{challenge['challenge_id']}/review-answers",
        json={
            "review_text": "emailの入力検証が不足しています。責務も混ざっているため、検証と保存処理を分けるべきです。",
        },
    )

    assert review_response.status_code == 200
    review = review_response.json()
    assert review["answer_id"]
    assert review["feedback"]["scores"]["issue_detection"] >= 0

    refactor_response = client.post(
        f"/api/challenges/{challenge['challenge_id']}/refactor-submissions",
        json={
            "answer_id": review["answer_id"],
            "refactored_code": """type UserInput = { email?: string; age?: number };

function buildPayload(input: UserInput) {
  if (!input.email) {
    throw new Error("email is required");
  }
  return { email: input.email.toLowerCase(), age: input.age ?? 18 };
}

export function saveUser(input: UserInput) {
  return fetch("/api/users", { method: "POST", body: JSON.stringify(buildPayload(input)) });
}
""",
        },
    )

    assert refactor_response.status_code == 200
    refactor = refactor_response.json()
    assert refactor["score"] >= 80
