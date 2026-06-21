from app.schemas.challenge import (
    ChallengeCreateRequest,
    HiddenIssue,
    RefactorEvaluation,
    ReviewFeedback,
    ReviewScores,
)


class AiService:
    """Deterministic AI boundary for the MVP scaffold.

    The implementation is intentionally local so the first user flow can be
    developed without API keys, network failures, or token cost. Replace this
    class with an OpenAI-backed implementation behind the same methods.
    """

    def generate_challenge(self, request: ChallengeCreateRequest) -> dict[str, object]:
        code = """type UserInput = {
  name?: string;
  email?: string;
  age?: number;
};

export function saveUser(input: UserInput) {
  const data: any = {};

  if (input.name) {
    data.name = input.name.trim();
  }

  data.email = input.email!.toLowerCase();
  data.age = input.age || 18;

  console.log("saving user", data);
  return fetch("/api/users", {
    method: "POST",
    body: JSON.stringify(data),
  });
}
"""

        issues = [
            HiddenIssue(
                title="入力検証が不足している",
                description="emailの存在確認なしに非nullアサーションを使っており、実行時エラーになる可能性があります。",
                severity="high",
                suggestion="必須項目を先に検証し、失敗時は明確なエラーを返します。",
            ),
            HiddenIssue(
                title="デフォルト値の扱いが曖昧",
                description="age || 18 は 0 を不正に18へ置き換えるため、境界値の扱いが不正確です。",
                severity="medium",
                suggestion="nullish coalescingを使い、意図した未指定だけを補完します。",
            ),
            HiddenIssue(
                title="責務が混ざっている",
                description="入力整形、検証、API通信、ログ出力が1つの関数にまとまっています。",
                severity="medium",
                suggestion="検証とペイロード作成を別関数に分離します。",
            ),
        ]

        return {
            "scenario": "ユーザー登録フォームの入力を整形して保存するTypeScriptコードです。",
            "original_code": code,
            "hidden_issues": issues,
            "model_review": "入力検証、境界値、責務分離を中心に指摘するとよい問題です。",
            "model_refactor_policy": "バリデーションとペイロード作成を分け、未入力時の挙動を明確にします。",
        }

    def review_answer(self, review_text: str, hidden_issues: list[HiddenIssue]) -> ReviewFeedback:
        normalized_text = review_text.lower()
        found_points = []
        missed_points = []

        for issue in hidden_issues:
            keywords = self._issue_keywords(issue.title)
            if any(keyword in normalized_text or keyword in review_text for keyword in keywords):
                found_points.append(issue.title)
            else:
                missed_points.append(issue.title)

        issue_score = round(len(found_points) / len(hidden_issues) * 100)
        explanation_score = 75 if "なぜ" in review_text or "ため" in review_text else 55
        suggestion_score = 80 if "分け" in review_text or "直" in review_text or "検証" in review_text else 55

        return ReviewFeedback(
            summary="主要な観点をどれだけ具体的に説明できているかを評価しました。",
            found_points=found_points,
            missed_points=missed_points,
            practical_comment_examples=[
                "emailが未入力のときに実行時エラーになるため、API呼び出し前に必須項目を検証したいです。",
                "入力整形と保存処理を分けると、テストしやすく変更にも強くなります。",
            ],
            scores=ReviewScores(
                issue_detection=issue_score,
                explanation=explanation_score,
                suggestion=suggestion_score,
                practicality=70,
            ),
        )

    def evaluate_refactor(self, refactored_code: str) -> tuple[int, RefactorEvaluation]:
        has_validation = "throw" in refactored_code or "Error" in refactored_code
        has_nullish = "??" in refactored_code
        has_split_function = refactored_code.count("function ") + refactored_code.count("=>") >= 2

        score = 40 + (20 if has_validation else 0) + (20 if has_nullish else 0) + (20 if has_split_function else 0)

        improvement_points = []
        if not has_validation:
            improvement_points.append("必須項目の検証を明示すると、失敗時の挙動が読みやすくなります。")
        if not has_nullish:
            improvement_points.append("デフォルト値には || より ?? を使うと、0などの有効値を保てます。")
        if not has_split_function:
            improvement_points.append("検証、整形、通信を分けるとテストしやすくなります。")

        return score, RefactorEvaluation(
            summary="元の問題をどれだけ解消できているかを評価しました。",
            good_points=["改善コードを提出できています。"],
            improvement_points=improvement_points,
            model_code="""type UserInput = {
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
}
""",
        )

    def _issue_keywords(self, issue_title: str) -> list[str]:
        if "入力検証" in issue_title:
            return ["入力", "検証", "email", "undefined", "未入力", "非null"]
        if "デフォルト値" in issue_title:
            return ["デフォルト", "age", "||", "??", "境界値"]
        if "責務" in issue_title:
            return ["責務", "分離", "関数", "テスト"]
        return [issue_title]


ai_service = AiService()
