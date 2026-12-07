# hakka-go

給都會客家上班族的客語微學習 Web App。以每天 3–5 分鐘情境課程、語音角色對練與同鄉打卡圈，陪你把聽得懂的客語重新說出口。

## 功能

- 四縣腔、海陸腔情境短課：客語漢字、拼音、華語翻譯與瀏覽器語音播放／慢速播放。
- 角色對練：瀏覽器 Web Speech API 語音輸入及語音合成；支援文字輸入。設定 OpenAI API Key 後由模型回應，未設定時自動使用內建 Mock 對話。
- 每日任務、心得貼文、常用短語快速插入與按讚。
- SQLite 開箱即用；Render 可用 `DATABASE_URL` 切換 PostgreSQL。首次啟動自動建立資料表與示範內容。

## 本地啟動

需要 Python 3.11。

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # 可選，未設定 API Key 也能使用
python app.py
```

前往 http://127.0.0.1:5000。若想用 OpenAI 對練，在 `.env` 設定 `OPENAI_API_KEY`，可選設定 `OPENAI_MODEL`（預設 `gpt-4o-mini`）。不設定 Key 時自動降級 Mock 模式。語音辨識需支援 Web Speech API 的瀏覽器；文字輸入仍可使用。

## 部署到 Render

1. 將專案推送到 GitHub。
2. 在 Render 選 **New → Blueprint**，連結專案並套用 `render.yaml`。Blueprint 會建立 Web Service 與 PostgreSQL 資料庫。
3. 到 Web Service 的 Environment 設定 `OPENAI_API_KEY`（可不設，會使用 Mock），可視需求設定 `OPENAI_MODEL`。`DATABASE_URL` 由 Blueprint 自動連結資料庫。
4. 部署完成後開啟 Render 提供的網址。

`render.yaml` 的啟動指令為 `gunicorn app:app`。本地未設定 `DATABASE_URL` 時使用專案目錄的 `hakka.db`；Render 使用 PostgreSQL。不要把 `.env` 或 API Key 推送到 GitHub。

## API

- `GET /api/lessons?dialect=四縣腔|海陸腔`
- `GET /api/task`
- `GET /api/posts`、`POST /api/posts`、`POST /api/posts/:id/like`
- `POST /api/roleplay`，JSON body：`{"utterance":"...","dialect":"四縣腔"}`
