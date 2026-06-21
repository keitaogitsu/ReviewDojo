import { useState } from "react";
import {
  Challenge,
  RefactorResult,
  ReviewAnswer,
  createChallenge,
  submitRefactor,
  submitReview,
} from "./api";

const initialReview =
  "emailの入力検証が不足していて、未入力の場合に実行時エラーになる可能性があります。責務も混ざっているため、検証と保存処理を分けるべきです。";

const initialRefactor = `type UserInput = {
  name?: string;
  email?: string;
  age?: number;
};

function buildUserPayload(input: UserInput) {
  if (!input.email) {
    throw new Error("email is required");
  }

  return {
    name: input.name?.trim() ?? "",
    email: input.email.toLowerCase(),
    age: input.age ?? 18,
  };
}

export function saveUser(input: UserInput) {
  return fetch("/api/users", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(buildUserPayload(input)),
  });
}`;

export function App() {
  const [challenge, setChallenge] = useState<Challenge | null>(null);
  const [reviewText, setReviewText] = useState(initialReview);
  const [reviewAnswer, setReviewAnswer] = useState<ReviewAnswer | null>(null);
  const [refactoredCode, setRefactoredCode] = useState(initialRefactor);
  const [refactorResult, setRefactorResult] = useState<RefactorResult | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");

  async function runAction(action: () => Promise<void>) {
    setIsLoading(true);
    setErrorMessage("");
    try {
      await action();
    } catch (error) {
      setErrorMessage(error instanceof Error ? error.message : "Unexpected error occurred.");
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">ReviewDojo MVP</p>
          <h1>コードレビュー練習</h1>
        </div>
        <button
          className="primary-button"
          type="button"
          disabled={isLoading}
          onClick={() =>
            runAction(async () => {
              const nextChallenge = await createChallenge();
              setChallenge(nextChallenge);
              setReviewAnswer(null);
              setRefactorResult(null);
            })
          }
        >
          問題を生成
        </button>
      </header>

      {errorMessage && <p className="error-message">{errorMessage}</p>}

      <section className="workspace" aria-label="Review workflow">
        <div className="panel">
          <div className="panel-heading">
            <span>Step 1</span>
            <h2>問題コード</h2>
          </div>
          {challenge ? (
            <>
              <p className="scenario">{challenge.scenario}</p>
              <pre className="code-block">{challenge.original_code}</pre>
            </>
          ) : (
            <p className="empty-state">問題を生成すると、ここにレビュー対象コードが表示されます。</p>
          )}
        </div>

        <div className="panel">
          <div className="panel-heading">
            <span>Step 2</span>
            <h2>レビュー回答</h2>
          </div>
          <textarea
            value={reviewText}
            onChange={(event) => setReviewText(event.target.value)}
            rows={8}
            disabled={!challenge || isLoading}
          />
          <button
            className="secondary-button"
            type="button"
            disabled={!challenge || isLoading}
            onClick={() =>
              runAction(async () => {
                if (!challenge) return;
                const answer = await submitReview(challenge.challenge_id, reviewText);
                setReviewAnswer(answer);
                setRefactorResult(null);
              })
            }
          >
            レビューを提出
          </button>

          {reviewAnswer && (
            <FeedbackBlock
              title="添削結果"
              items={[
                reviewAnswer.feedback.summary,
                `発見: ${reviewAnswer.feedback.found_points.join(" / ") || "なし"}`,
                `見落とし: ${reviewAnswer.feedback.missed_points.join(" / ") || "なし"}`,
                `問題発見力: ${reviewAnswer.feedback.scores.issue_detection}`,
              ]}
            />
          )}
        </div>

        <div className="panel">
          <div className="panel-heading">
            <span>Step 3</span>
            <h2>改善コード</h2>
          </div>
          <textarea
            className="code-input"
            value={refactoredCode}
            onChange={(event) => setRefactoredCode(event.target.value)}
            rows={18}
            disabled={!reviewAnswer || isLoading}
          />
          <button
            className="secondary-button"
            type="button"
            disabled={!challenge || !reviewAnswer || isLoading}
            onClick={() =>
              runAction(async () => {
                if (!challenge || !reviewAnswer) return;
                const result = await submitRefactor(challenge.challenge_id, reviewAnswer.answer_id, refactoredCode);
                setRefactorResult(result);
              })
            }
          >
            改善コードを提出
          </button>

          {refactorResult && (
            <FeedbackBlock
              title={`評価結果 ${refactorResult.score}点`}
              items={[
                refactorResult.evaluation.summary,
                ...refactorResult.evaluation.good_points,
                ...refactorResult.evaluation.improvement_points,
              ]}
            />
          )}
        </div>
      </section>
    </main>
  );
}

function FeedbackBlock({ title, items }: { title: string; items: string[] }) {
  return (
    <div className="feedback">
      <h3>{title}</h3>
      <ul>
        {items.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
    </div>
  );
}
