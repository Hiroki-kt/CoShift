# Shift Scheduling MVP

GCP × Next.js × Python(OR-Tools) × LLMエージェント によるシフトスケジューリングシステム

## アーキテクチャ

- **フロントエンド**: Next.js (App Router)
- **バックエンド**: FastAPI (Cloud Run)
- **データベース**: Cloud SQL (PostgreSQL)
- **LLM**: Vertex AI (Gemini)
- **デプロイ**: GCP (Cloud Run, Cloud SQL, Secret Manager)

## 主要機能

1. **制約入力**: 自然文からDSLへの変換
2. **自動スケジューリング**: OR-Tools CP-SATによる最適化
3. **手動調整**: ドラッグ&ドロップでのスケジュール編集
4. **制約提案**: 手直し結果から新制約の自動提案

## 開発計画

- Day 1-2: スキーマ・APIひな形、Next.js 初期画面、Auth
- Day 3-4: LLM Parser（free-text→DSL）＋スキーマ検証
- Day 5-6: OR-Tools最小モデル＋ドラフト保存
- Day 7: グリッドUI（D&D）＋即時検証
- Day 8: 提案生成／承認→確定

## ディレクトリ構造

```
app/
├── frontend/          # Next.js アプリケーション
├── backend/           # FastAPI アプリケーション
├── database/          # データベーススキーマ・マイグレーション
├── infrastructure/    # GCP インフラ設定
└── docs/             # ドキュメント
```
