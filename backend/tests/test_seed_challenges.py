import json
from collections import Counter
from pathlib import Path

from app.schemas.challenge import ChallengeCreateRequest, HiddenIssue


SEED_FILE = Path(__file__).parents[1] / "app" / "seed_challenges.json"


def test_seed_challenges_have_five_items_per_difficulty() -> None:
    challenges = json.loads(SEED_FILE.read_text())

    assert len(challenges) == 15
    assert Counter(challenge["difficulty"] for challenge in challenges) == {
        "beginner": 5,
        "intermediate": 5,
        "advanced": 5,
    }


def test_seed_challenges_match_supported_request_values() -> None:
    challenges = json.loads(SEED_FILE.read_text())

    for challenge in challenges:
        ChallengeCreateRequest(
            language=challenge["language"],
            difficulty=challenge["difficulty"],
            focus_area=challenge["focus_area"],
            code_length=challenge["code_length"],
        )

        for issue in challenge["hidden_issues"]:
            HiddenIssue.model_validate(issue)
