# 今日の予定アシスタント

Google Calendarの予定を毎朝8:00にClaude AIで分析し、「今日すべきこと」をデスクトップ通知でお知らせするアプリです。

## 機能

- Google Calendarから当日の予定を自動取得
- Claude AIが予定を分析し、準備事項・アドバイスを生成
- 毎朝8:00にデスクトップ通知（時刻は変更可能）
- ターミナルにも詳細レポートを表示

## セットアップ手順

### 1. Python環境の準備

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Google Calendar APIの設定

1. [Google Cloud Console](https://console.cloud.google.com/) にアクセス
2. 新規プロジェクトを作成（または既存を選択）
3. 「APIとサービス」→「ライブラリ」から **Google Calendar API** を有効化
4. 「APIとサービス」→「認証情報」→「認証情報を作成」→「OAuthクライアントID」
5. アプリケーションの種類: **デスクトップアプリ**
6. 作成後、JSONファイルをダウンロードし、**`credentials.json`** という名前でこのディレクトリに配置

### 3. 環境変数の設定

```bash
cp .env.example .env
```

`.env` を編集:

```env
ANTHROPIC_API_KEY=sk-ant-...  # https://console.anthropic.com/ で取得
TIMEZONE=Asia/Tokyo
NOTIFY_TIME=08:00
```

### 4. 初回認証

初回実行時にブラウザが開き、Googleアカウントの認証を求められます。

```bash
python main.py --now
```

認証後、`token.json` が自動生成され、以降は自動ログインされます。

### 5. 常駐起動（毎朝8:00通知）

```bash
python main.py
```

バックグラウンドで動かす場合（Linux）:
```bash
nohup python main.py &
```

## 使い方

| コマンド | 説明 |
|---------|------|
| `python main.py` | 毎朝8:00に通知する常駐モード |
| `python main.py --now` | 今すぐ予定を取得して通知 |

## ファイル構成

```
.
├── main.py              # メイン・スケジューラー
├── google_calendar.py   # Google Calendar API連携
├── ai_advisor.py        # Claude AI分析
├── notifier.py          # デスクトップ通知
├── requirements.txt     # 依存パッケージ
├── .env.example         # 環境変数テンプレート
├── .env                 # 環境変数（要作成・gitignore済み）
├── credentials.json     # Google OAuth認証情報（要配置・gitignore済み）
└── token.json           # 認証トークン（自動生成・gitignore済み）
```

## 通知例

**デスクトップ通知タイトル:**
```
今日の予定 (03/13) - 午前会議・夕方締め切りあり
```

**ターミナル表示:**
```
============================================================
  今日の予定アシスタント
============================================================

【今日のスケジュール】
       09:00 - 10:00  チームミーティング
       14:00 - 15:00  クライアント打ち合わせ  📍 渋谷オフィス
                終日  プロジェクト提案書 締め切り

【AIアドバイス】
- チームミーティング前に議題を確認しておきましょう
- クライアント打ち合わせは渋谷なので13:30には出発を
- 提案書は午前中に仕上げると余裕ができます
============================================================
```
