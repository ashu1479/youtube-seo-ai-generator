# YouTube SEO AI Generator

A one-page YouTube metadata generator using HTML/CSS/JavaScript, FastAPI, Gemini and SQLite.

## Run locally (Windows PowerShell)

1. Install Python 3.11+.
2. Open this folder in VS Code / terminal.
3. Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
```

4. Set your Gemini API key (get one from Google AI Studio):

```powershell
$env:GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
```

5. Start the app:

```powershell
uvicorn main:app --reload
```

6. Open http://127.0.0.1:8000

## Deploy on Railway

1. Push this folder to a GitHub repository.
2. In Railway, create a project and deploy from that GitHub repo.
3. Add the environment variable `GEMINI_API_KEY` in Railway Variables.
4. Set the start command to:

```bash
uvicorn main:app --host 0.0.0.0 --port $PORT
```

5. Generate a public domain from Railway Networking.

Optional variables:
- `GEMINI_MODEL` (defaults to `gemini-3.8-flash`)
- `DATABASE_PATH` (defaults to `youtube_seo.db`)

## Important hosting note

SQLite is suitable for a quick demo. On Railway, the filesystem may be ephemeral unless you attach a persistent volume and set `DATABASE_PATH` to a path on that volume. For a multi-user or long-term app, use Railway PostgreSQL.

## Scope / limitations

The app generates relevance-based SEO suggestions. It does not access live YouTube search trends or analytics, and it cannot guarantee CTR, views, watch time or subscriber growth. A later version can add YouTube Data API / Analytics API integrations.
