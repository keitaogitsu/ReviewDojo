# 現状のスクリプト構成

このドキュメントは、ReviewDojo の現在の実装ファイルがどこにあり、何を担当しているかを把握するためのメモです。

現時点の実装は、MVP の「1問解く体験」を確認するために、バックエンドは FastAPI、フロントエンドは React + TypeScript + Vite で最小構成になっています。

## 全体構成

```text
backend/   FastAPI API、サービス層、スキーマ、DBモデル、テスト
frontend/  React画面、APIクライアント、Vite設定
docs/      設計書と実装メモ
```

## バックエンド

### 実行入口

| ファイル | 役割 |
| --- | --- |
| `backend/run_dev.py` | 開発用サーバーの起動スクリプトです。`uvicorn` で `app.main:app` を起動し、`backend/app` 配下だけを自動リロード対象にします。 |
| `backend/app/main.py` | FastAPI アプリ本体です。CORS、APIルーター、`/health` エンドポイントを定義します。 |

### API層

| ファイル | 役割 |
| --- | --- |
| `backend/app/api/routes.py` | APIエンドポイントを定義します。問題生成、レビュー回答提出、改善コード提出を受け取り、`ChallengeService` に処理を委譲します。 |
| `backend/app/api/__init__.py` | APIパッケージを示す初期化ファイルです。現時点ではロジックはありません。 |

現在のAPIは以下です。

| メソッド | パス | 概要 |
| --- | --- | --- |
| `GET` | `/health` | APIのヘルスチェックを返します。 |
| `POST` | `/api/challenges` | 問題コードを生成し、`challenge_id`、シナリオ、問題コードを返します。 |
| `POST` | `/api/challenges/{challenge_id}/review-answers` | ユーザーのレビュー回答を受け取り、AIフィードバック形式の結果を返します。 |
| `POST` | `/api/challenges/{challenge_id}/refactor-submissions` | 改善コードを受け取り、評価結果とスコアを返します。 |

### サービス層

| ファイル | 役割 |
| --- | --- |
| `backend/app/services/challenge_service.py` | MVPの学習フローを管理します。問題、レビュー回答、改善コード提出をインメモリで保持し、AI境界である `ai_service` を呼び出します。 |
| `backend/app/services/ai_service.py` | 現在はOpenAI APIではなく、固定・決定的なスタブ応答を返します。問題生成、レビュー添削、改善コード評価の3つのメソッドを提供します。 |
| `backend/app/services/__init__.py` | サービスパッケージを示す初期化ファイルです。現時点ではロジックはありません。 |

`challenge_service.py` は現在、DBではなくプロセス内の辞書に問題と回答を保存します。そのため、開発サーバーを再起動すると生成済みの問題や回答は消えます。

`ai_service.py` は将来的に OpenAI API 実装へ差し替える想定の境界です。呼び出し側は `generate_challenge`、`review_answer`、`evaluate_refactor` の戻り値だけに依存しています。

### スキーマ

| ファイル | 役割 |
| --- | --- |
| `backend/app/schemas/challenge.py` | APIのリクエスト・レスポンス型を Pydantic で定義します。言語、難易度、レビュー観点、文字数制限、スコア範囲などのバリデーションもここにあります。 |
| `backend/app/schemas/__init__.py` | スキーマパッケージを示す初期化ファイルです。現時点ではロジックはありません。 |

主なスキーマは以下です。

| スキーマ | 概要 |
| --- | --- |
| `ChallengeCreateRequest` | 問題生成条件です。言語、難易度、レビュー観点、コード長を持ちます。 |
| `ChallengeCreateResponse` | 生成された問題ID、シナリオ、問題コードです。 |
| `ReviewAnswerRequest` | ユーザーのレビュー本文です。20〜4000文字に制限されています。 |
| `ReviewFeedback` | レビュー添削結果です。総評、発見点、見落とし、コメント例、スコアを持ちます。 |
| `RefactorSubmissionRequest` | 改善コード提出です。回答IDと20〜8000文字の改善コードを持ちます。 |
| `RefactorEvaluation` | 改善コード評価です。総評、良い点、改善点、模範コードを持ちます。 |
| `ErrorResponse` | APIエラーの共通レスポンス形式です。 |

### DB関連

| ファイル | 役割 |
| --- | --- |
| `backend/app/database.py` | SQLAlchemy のエンジン、セッション、`Base`、`get_db` を定義します。`DATABASE_URL` がない場合は `sqlite:///./reviewdojo.db` を使います。 |
| `backend/app/models/review.py` | 将来DBに保存するための SQLAlchemy モデルです。問題、レビュー回答、改善コード提出の3テーブルを定義します。`hidden_issues` は問題点の配列をJSONとして保持します。 |
| `backend/app/models/__init__.py` | モデルパッケージの公開対象をまとめる初期化ファイルです。 |

DB関連のファイルは用意されていますが、現在のAPIフローではまだ `ChallengeService` がインメモリ保存を使っているため、実リクエスト処理には接続されていません。

### プロンプト

| ファイル | 役割 |
| --- | --- |
| `backend/app/prompts/challenge_generation.txt` | 問題コード生成用のプロンプトです。JSON Schema に準拠したJSONだけを返す方針が書かれています。 |
| `backend/app/prompts/review_feedback.txt` | ユーザーのレビュー回答を添削するためのプロンプトです。問題発見力、説明力、改善提案力、実務レビューらしさを評価対象にします。 |
| `backend/app/prompts/refactor_evaluation.txt` | 改善コードを評価するためのプロンプトです。元の問題の解消、新しい問題、可読性の観点で評価します。 |

現時点の `ai_service.py` はこれらのプロンプトファイルをまだ読み込んでいません。OpenAI API連携を実装する段階で、プロンプトをコードから分離して再利用するための配置です。

### シードデータ

| ファイル | 役割 |
| --- | --- |
| `backend/app/seed_challenges.json` | 問題コード、隠し問題点、模範レビュー、改善方針を含むシード問題データです。TypeScriptの初級・中級・上級問題が難易度ごとに5件ずつ含まれています。 |
| `backend/seed_challenges.py` | `seed_challenges.json` を読み込み、SQLAlchemyモデルを使って `review_challenges` テーブルへupsertするスクリプトです。直接実行すると投入件数を表示します。 |

シード投入スクリプトはDBへデータを入れる用途ですが、実行中のAPIフローはまだ `ChallengeService` のインメモリ保存を使っているため、問題生成時にはこのシードデータを参照していません。

### テストと設定

| ファイル | 役割 |
| --- | --- |
| `backend/tests/test_api.py` | FastAPI の `TestClient` を使い、問題生成、レビュー提出、改善コード提出までの一連の学習フローをテストします。 |
| `backend/tests/test_seed_challenges.py` | シード問題が難易度ごとに5件ずつ、合計15件あることと、各値がAPIスキーマで扱える形式になっていることを検証します。 |
| `backend/requirements.txt` | バックエンド依存関係です。FastAPI、uvicorn、Pydantic、SQLAlchemy、pytest、httpx が含まれます。 |
| `pytest.ini` | pytest の設定です。`backend` を Python path に追加し、`backend/tests` をテスト対象にします。 |
| `pyrightconfig.json` | Pyright の型チェック設定です。`backend/.venv` と `backend` 配下を基準にします。 |

## フロントエンド

### 実行入口と画面

| ファイル | 役割 |
| --- | --- |
| `frontend/index.html` | ViteアプリのHTML入口です。`#root` を用意し、`/src/main.tsx` を読み込みます。 |
| `frontend/src/main.tsx` | Reactアプリのエントリーポイントです。`App` を `#root` にマウントします。 |
| `frontend/src/App.tsx` | MVPの画面本体です。問題生成、レビュー回答、改善コード提出の3ステップを1画面で管理します。 |
| `frontend/src/styles.css` | 画面全体、3カラムの作業領域、ボタン、入力欄、フィードバック表示のスタイルを定義します。 |
| `frontend/src/vite-env.d.ts` | Vite の型定義参照ファイルです。 |

`App.tsx` は現在、フォーム状態、ローディング状態、エラーメッセージ、API呼び出し結果をローカル state で管理しています。Monaco Editor はまだ導入されておらず、コード入力は `textarea` で実装されています。

### APIクライアント

| ファイル | 役割 |
| --- | --- |
| `frontend/src/api.ts` | バックエンドAPIとの通信処理とレスポンス型を定義します。`createChallenge`、`submitReview`、`submitRefactor` を公開します。 |

`VITE_API_BASE_URL` が設定されていればその値を使い、未設定なら `http://localhost:8000` にリクエストします。APIエラー時はバックエンドの `error.message` または FastAPI のバリデーションエラーを読み取り、画面側で表示できる `Error` として投げます。

### フロントエンド設定

| ファイル | 役割 |
| --- | --- |
| `frontend/package.json` | npm scripts と依存関係を定義します。`dev`、`build`、`preview` が用意されています。 |
| `frontend/package-lock.json` | npm依存関係のロックファイルです。 |
| `frontend/vite.config.ts` | Vite設定です。Reactプラグインを使い、開発サーバーのポートを `5173` に固定します。 |
| `frontend/tsconfig.json` | TypeScript設定です。`strict` を有効にし、`src` 配下を対象にします。 |

## 現在の処理フロー

```mermaid
sequenceDiagram
    participant User as User
    participant UI as frontend/App.tsx
    participant API as backend/routes.py
    participant Service as ChallengeService
    participant AI as AiService stub

    User->>UI: 問題を生成
    UI->>API: POST /api/challenges
    API->>Service: create_challenge
    Service->>AI: generate_challenge
    AI-->>Service: 固定の問題データ
    Service-->>API: challenge_id, scenario, original_code
    API-->>UI: 問題表示用レスポンス

    User->>UI: レビューを提出
    UI->>API: POST /api/challenges/{id}/review-answers
    API->>Service: submit_review_answer
    Service->>AI: review_answer
    AI-->>Service: 添削結果
    Service-->>API: answer_id, feedback
    API-->>UI: 添削結果

    User->>UI: 改善コードを提出
    UI->>API: POST /api/challenges/{id}/refactor-submissions
    API->>Service: submit_refactor
    Service->>AI: evaluate_refactor
    AI-->>Service: 評価スコアと改善コメント
    Service-->>API: submission_id, score, evaluation
    API-->>UI: 評価結果
```

## 現時点で未接続・今後接続する想定の要素

| 要素 | 現状 | 今後の接続先 |
| --- | --- | --- |
| OpenAI API | 未接続。`AiService` が固定応答を返します。 | `backend/app/services/ai_service.py` の内部実装を差し替えます。 |
| プロンプトファイル | 配置済みですが未読込です。 | OpenAI API呼び出し時に読み込み、入力値を埋め込みます。 |
| DBモデル | SQLAlchemyモデルは定義済みですがAPIから未使用です。 | `ChallengeService` でセッションを使い、問題・回答・提出を永続化します。 |
| シード問題 | JSONとDB投入スクリプトは配置済みですがAPIから未使用です。 | 問題生成時の再利用、またはAIコスト削減用の問題プールとして使います。 |
| Monaco Editor | 技術スタックにはありますが未導入です。 | 改善コード入力欄や問題コード表示を置き換えます。 |
| Tailwind CSS | 技術スタックにはありますが未導入です。 | 現在の `styles.css` を置き換えるか、段階的に併用します。 |

## 開発時によく使うコマンド

### バックエンド

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_dev.py
```

### フロントエンド

```bash
cd frontend
npm install
npm run dev
```

### テスト

```bash
pytest
```

### シード投入

```bash
cd backend
python seed_challenges.py
```
