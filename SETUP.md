# Shift Scheduling MVP - セットアップガイド

## 概要

このプロジェクトは、GCP × Next.js × Python(OR-Tools) × LLMエージェントによるシフトスケジューリングシステムのMVPです。

## アーキテクチャ

- **フロントエンド**: Next.js (App Router) - ポート3000
- **バックエンド**: FastAPI - ポート8000
- **データベース**: PostgreSQL (Cloud SQL)
- **LLM**: Vertex AI (Gemini)
- **デプロイ**: GCP (Cloud Run, Cloud SQL, Secret Manager)

## ローカル開発環境のセットアップ

### 前提条件

- Node.js 22+ (Next.js 14対応)
- Python 3.12+
- [uv](https://docs.astral.sh/uv/) (Python package manager)
- Docker & Docker Compose
- GCP アカウント（Vertex AI使用時）

### 1. リポジトリのクローンと依存関係のインストール

```bash
# リポジトリをクローン
git clone <repository-url>
cd shift-scheduling-mvp

# uvのインストール（まだインストールしていない場合）
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.cargo/env

# 依存関係のインストール
npm install
cd frontend && npm install && npm install -g next@14.2.18 && cd ..
cd backend && ./scripts/setup.sh && cd ..

# または一括セットアップ
npm run setup
```

### 2. 環境変数の設定

```bash
# 環境変数ファイルを作成
cp env.example .env

# .envファイルを編集
# DATABASE_URL=postgresql://postgres:postgres@localhost:5432/shift_scheduling
# VERTEX_AI_PROJECT_ID=your-gcp-project-id
# VERTEX_AI_LOCATION=us-central1
```

### 3. データベースの起動

```bash
# Docker ComposeでPostgreSQLを起動
docker-compose up -d postgres

# データベースの初期化（初回のみ）
docker-compose exec postgres psql -U postgres -d shift_scheduling -f /docker-entrypoint-initdb.d/init.sql
```

### 4. アプリケーションの起動

#### オプション1: 個別起動

```bash
# バックエンド起動（uv使用）
cd backend
uv run uvicorn main:app --reload --port 8000

# またはMakefile使用
cd backend
make run

# フロントエンド起動（別ターミナル）
cd frontend
npm run dev
```

#### オプション2: Docker Compose

```bash
# 全サービスを起動
docker-compose up --build
```

### 5. アクセス

- フロントエンド: http://localhost:3000
- バックエンドAPI: http://localhost:8000
- API仕様書: http://localhost:8000/docs

## 主要機能

### 1. 制約エディタ
- 自然言語で制約を入力
- LLMがDSLに変換
- 制約テンプレートの管理

### 2. スケジュールグリッド
- ドラッグ&ドロップで手動調整
- リアルタイム違反検出
- 自動スケジュール生成

### 3. 違反パネル
- 制約違反の表示
- エラー/警告/情報の分類
- 詳細な違反情報

### 4. 提案パネル
- 手動編集から新制約を提案
- 最適化の提案
- 信頼度の表示

## 制約テンプレート

### ハード制約
- `min_staff_per_shift`: シフトごとの最小スタッフ数
- `no_consecutive_night`: 連続夜勤の禁止
- `max_shifts_per_week`: 週あたりの最大シフト数

### ソフト制約
- `prefer_day_shift`: 日勤希望
- `avoid_pair`: 特定のペアを避ける

## API エンドポイント

### 制約関連
- `POST /api/constraints/parse`: 制約の解析
- `GET /api/constraints/rules/{unit_id}`: 制約ルール一覧
- `GET /api/constraints/templates`: 制約テンプレート一覧

### ソルバー関連
- `POST /api/solver/solve`: スケジュール生成開始
- `GET /api/solver/jobs/{job_id}`: ジョブ状態確認
- `GET /api/solver/jobs/{job_id}/result`: 結果取得

### スケジュール関連
- `GET /api/schedules/{draft_id}`: スケジュール取得
- `PATCH /api/schedules/{draft_id}/edit`: 手動編集
- `POST /api/schedules/{draft_id}/apply`: スケジュール確定

### 提案関連
- `POST /api/suggest/constraints`: 制約提案生成
- `POST /api/suggest/optimization`: 最適化提案

## GCPデプロイ

### 1. 前提条件
- GCPプロジェクトの作成
- 必要なAPIの有効化
- サービスアカウントの作成

### 2. Terraformでのインフラ構築

```bash
cd infrastructure/terraform

# 初期化
terraform init

# 計画確認
terraform plan -var="project_id=your-project-id"

# 適用
terraform apply -var="project_id=your-project-id"
```

### 3. Cloud Buildでのデプロイ

```bash
# Cloud Buildトリガーの設定
gcloud builds triggers create github \
  --repo-name=shift-scheduling-mvp \
  --repo-owner=your-github-username \
  --branch-pattern="^main$" \
  --build-config=infrastructure/cloudbuild.yaml
```

## 開発の流れ

### 1. 制約の入力
```
例: "夜勤は最低3名必要、連続夜勤は禁止、週5回まで"
```

### 2. 自動スケジュール生成
- OR-Tools CP-SATで最適化
- 制約を満たすスケジュールを生成

### 3. 手動調整
- ドラッグ&ドロップで編集
- リアルタイムで違反チェック

### 4. 制約提案
- 手動編集のパターンを分析
- 新たな制約ルールを提案

### 5. スケジュール確定
- 違反がないことを確認
- 正式なスケジュールとして確定

## トラブルシューティング

### よくある問題

1. **データベース接続エラー**
   - PostgreSQLが起動しているか確認
   - 接続文字列が正しいか確認

2. **LLM API エラー**
   - Vertex AI APIが有効化されているか確認
   - 認証情報が正しいか確認

3. **OR-Tools エラー**
   - Python依存関係が正しくインストールされているか確認
   - メモリ不足の場合は制約を減らす

### ログの確認

```bash
# バックエンドログ
docker-compose logs backend

# フロントエンドログ
docker-compose logs frontend

# データベースログ
docker-compose logs postgres
```

## 次のステップ

1. **テスト環境の構築**
   - 単体テストの追加
   - 統合テストの実装

2. **機能拡張**
   - より多くの制約テンプレート
   - スケジュール履歴の管理
   - 通知機能の追加

3. **パフォーマンス最適化**
   - 大規模データセットへの対応
   - キャッシュの実装
   - 非同期処理の最適化

## サポート

問題が発生した場合は、以下を確認してください：

1. ログファイルの確認
2. 環境変数の設定
3. 依存関係のバージョン
4. GCPリソースの状態

詳細なドキュメントは `/docs` ディレクトリを参照してください。
