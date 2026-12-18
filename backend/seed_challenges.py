import json
from pathlib import Path

from app.database import Base, SessionLocal, engine
from app.models.review import ReviewChallenge


SEED_FILE = Path(__file__).parent / "app" / "seed_challenges.json"


def load_seed_challenges() -> list[dict]:
    return json.loads(SEED_FILE.read_text())


def upsert_seed_challenges() -> int:
    Base.metadata.create_all(bind=engine)
    challenges = load_seed_challenges()

    with SessionLocal() as db:
        for challenge_data in challenges:
            existing = db.get(ReviewChallenge, challenge_data["id"])
            if existing is None:
                db.add(ReviewChallenge(**challenge_data))
                continue

            for key, value in challenge_data.items():
                setattr(existing, key, value)

        db.commit()

    return len(challenges)


if __name__ == "__main__":
    count = upsert_seed_challenges()
    print(f"Seeded {count} review challenges.")
