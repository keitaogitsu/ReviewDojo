# ReviewDojo

ReviewDojoは、コードレビュー力とリファクタリング力を鍛えるための学習アプリです。

最初のMVPでは、まず「1問解く体験」を完成させることを目的にしています。

1. レビュー対象の問題コードを生成する
2. ユーザーが日本語でレビューコメントを書く
3. レビュー内容に対するフィードバックを受け取る
4. 改善コードを提出する
5. 改善内容に対する評価を受け取る

## ディレクトリ構成

```text
backend/   FastAPI API。現時点ではインメモリで問題を保持する
frontend/  React + TypeScript + Vite の画面
docs/      プロダクト設計書、MVP設計書
```

## バックエンドの起動

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_dev.py
```

APIドキュメント:

```text
http://localhost:8000/docs
```

ヘルスチェック:

```bash
curl http://127.0.0.1:8000/health
```

期待するレスポンス:

```json
{"status":"ok"}
```

## フロントエンドの起動

```bash
cd frontend
npm install
npm run dev
```

アプリURL:

```text
http://localhost:5173
```

## 現在の実装メモ

- バックエンドは現在、OpenAI APIではなく固定のスタブ応答を返します。
- ユーザーが入力したコードは実行しません。
- データベース、認証、OpenAI API連携は「1問解く体験」を確認した後に追加します。
- `python run_dev.py` は `backend/app` だけを監視します。`.venv` 配下の変更で自動リロードが連発しないようにするためです。
