# タスク管理アプリ（優先度×期限）

Flask + SQLite（Render 永続ディスク）で動作する、シンプルな「いまやるべきタスク」ビューのアプリです。  
**優先度（A→B→C）** で並べ、同じ優先度は **期限の近い順** に表示します。  
カテゴリは **未登録なら自動で新規作成** されます。タスク完了はチェックボタンで即非表示。

---

## 主要仕様

- **タスク項目**：カテゴリー / タスク名 / 期限（年・月・日・時間） / 優先度（A,B,C）
- **表示**：未完了タスクのみを表示。`A優先 → 期限昇順`。期限超過は赤表示。
- **登録**：フォームから登録。カテゴリ名は既存候補（datalist）＋新規作成に対応。
- **完了**：チェックで完了（非表示化）。
- **時刻**：JST（Asia/Tokyo）基準。

---

## ローカル実行

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py  # http://localhost:5000
```

---

## GitHub にプッシュ

1. Git を初期化
   ```bash
   git init
   git add .
   git commit -m "Initial commit: task manager"
   ```
2. GitHub で **新規リポジトリ** を作成（例: `task-priority-app`）。
3. リモート登録＆プッシュ
   ```bash
   git remote add origin https://github.com/<your-username>/task-priority-app.git
   git branch -M main
   git push -u origin main
   ```

---

## Render でデプロイ

> Render は GitHub と連携して自動デプロイできます。無料プラン可。

1. https://render.com にサインアップ（GitHub 連携）。
2. **New +** → **Web Service** → GitHub リポジトリを選択。
3. 設定（Render が自動検出するが、必要なら以下を確認）
   - Environment: **Python**
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`
   - Region: お好みで（日本からなら Singapore など）
4. **Add Disk**（永続化のため推奨）
   - Name: `tasker-data`
   - Mount Path: `/opt/data`
   - Size: `1 GB`（必要に応じて）
5. デプロイ開始（数分で完了）。
6. 完了後の URL（`https://<service>.onrender.com`）にアクセス。

※ 本リポジトリには `render.yaml` も含めています。Render ダッシュボードから **Blueprint Deploy** を選ぶと、この設定で作成されます。

---

## 使い方

1. トップページに **未完了タスク** が表示されます（A→B→C、同一優先度は期限が早い順）。
2. 画面下部の **新規登録フォーム** からタスクを追加。
   - 「カテゴリー」は既存候補が表示されます。未登録名は **自動で新規作成**。
   - 「期限」は `YYYY-MM-DDTHH:MM`（例: 2025-08-30T21:30）。
   - 「優先度」は A / B / C。
3. タスクが終わったら **チェック** を押すと、即座に非表示になります。
4. `/all` にアクセスすると **完了済みを含む全タスク** の管理ビューを確認できます。

---

## よくある質問

- **時刻はどのタイムゾーン？**  
  入力・表示ともに **JST (Asia/Tokyo)** ベースです。内部的にも JST の時刻を保存しています。

- **データは消えない？**  
  Render の無料 Web Service はデプロイごとにファイルが初期化されます。  
  `ディスク（/opt/data）を追加` しておけば **SQLite データベースは永続化** されます。

- **パスワードやログインは？**  
  本アプリは単独ユーザー想定の最小構成です。将来の拡張で追加できます。

---

## 構成

- `app.py`：Flask アプリ本体（モデル・ルーティング・DB）
- `templates/`：画面テンプレート（Jinja2）
  - `base.html`
  - `index.html`
  - `all.html`
- `static/main.js`：完了チェックの非同期処理
- `requirements.txt`：依存パッケージ
- `render.yaml`：Render 用の Blueprint 設定
- `Procfile`：Heroku/Render 互換の起動定義

---

## 変更・拡張のアイデア

- カテゴリ別フィルタ、検索
- 期限が近い順の別タブ、今日/明日ビュー
- 通知（メール / Slack / LINE Notify 連携）
- マルチユーザー対応（ログイン機能）
- CSV インポート/エクスポート
