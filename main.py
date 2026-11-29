import os, json, sqlite3
from contextlib import closing
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from google import genai

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.getenv("DATABASE_PATH", os.path.join(APP_DIR, "youtube_seo.db"))
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

app = FastAPI(title="YouTube SEO AI Generator")
app.mount("/static", StaticFiles(directory=os.path.join(APP_DIR, "static")), name="static")

def init_db():
    with closing(sqlite3.connect(DB_PATH)) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS generations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                song_name TEXT, artist TEXT, topic TEXT, result_json TEXT
            )
        """)
        con.commit()

init_db()

class GenerateRequest(BaseModel):
    song_name: str = Field(min_length=1, max_length=160)
    artist: str = Field(min_length=1, max_length=160)
    topic: str = Field(min_length=1, max_length=1000)
    video_type: str = "Official Song / Music Video"
    language: str = "Hindi"
    audience: str = "India"
    channel_type: str = "Music / Devotional / Entertainment"
    extra_keywords: str = ""

@app.get("/")
def home():
    return FileResponse(os.path.join(APP_DIR, "static", "index.html"))

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/generate")
def generate(req: GenerateRequest):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY is not configured on the server.")

    prompt = f"""
You are an expert YouTube music-channel SEO strategist and metadata writer.
Create useful, accurate, audience-focused metadata for this video.

VIDEO DETAILS
Song name: {req.song_name}
Artist: {req.artist}
Video topic/context: {req.topic}
Video type: {req.video_type}
Language: {req.language}
Target audience/market: {req.audience}
Channel type: {req.channel_type}
Additional keywords: {req.extra_keywords or "None"}

Return ONLY valid JSON with this exact structure:
{{
  "title_options": [
    {{"title": "...", "angle": "...", "reason": "..."}}
  ],
  "recommended_title_index": 0,
  "description": "...",
  "hashtags": ["#..."],
  "youtube_tags": ["..."],
  "thumbnail_text_options": ["...", "...", "..."],
  "pinned_comment": "...",
  "optimization_notes": ["...", "...", "..."]
}}

Requirements:
- Give 6 distinct title options, not minor rewrites.
- Put the strongest, clearest option first. Make titles compelling without misleading clickbait.
- Keep titles readable and ideally under 100 characters.
- Write a complete YouTube description with a strong first 2 lines, song/artist details,
  a natural call to action, and relevant keywords. Do not invent credits, links, release dates,
  lyrics, or facts not supplied.
- Give 3-5 relevant hashtags and 25-30 relevant YouTube tags.
- Hashtags and tags must be relevant; do not stuff unrelated trending terms.
- Give 3 short thumbnail text options.
- Suggest a pinned comment that encourages genuine engagement.
- Explain briefly how the metadata supports discovery, clicks and viewer intent.
- Do not claim that any hashtag is currently trending or that any title guarantees CTR,
  views, watch time or subscribers. You do not have live YouTube trend data.
- Optimize for attracting the right viewers and setting accurate expectations so retention
  is not harmed by misleading packaging.
"""

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config={"response_mime_type": "application/json"}
        )
        result = json.loads(response.text)
        required = ["title_options", "description", "hashtags", "youtube_tags"]
        if not all(k in result for k in required):
            raise ValueError("Gemini response is missing required fields.")
        with closing(sqlite3.connect(DB_PATH)) as con:
            con.execute(
                "INSERT INTO generations(song_name, artist, topic, result_json) VALUES (?, ?, ?, ?)",
                (req.song_name, req.artist, req.topic, json.dumps(result, ensure_ascii=False))
            )
            con.commit()
        return result
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Generation failed: {str(exc)}")

@app.get("/api/history")
def history():
    with closing(sqlite3.connect(DB_PATH)) as con:
        rows = con.execute(
            "SELECT id, created_at, song_name, artist FROM generations ORDER BY id DESC LIMIT 20"
        ).fetchall()
    return [{"id": r[0], "created_at": r[1], "song_name": r[2], "artist": r[3]} for r in rows]
