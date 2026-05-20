"""FastAPI application — YouTube Transcript API."""
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from transcript_service import get_transcript, get_languages, export_transcript

app = FastAPI(title="YouTube Transcript API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://*.vercel.app",
        "https://youtube-transcript-app.vercel.app",
    ],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


def _http_status(err: dict) -> int:
    """Map internal error code to HTTP status code."""
    if err.get("code") == "RATE_LIMITED":
        return 429
    return 400


@app.get("/")
async def root():
    return {"status": "ok", "service": "YouTube Transcript API"}


@app.get("/api/transcript/{video_id}")
async def api_transcript(video_id: str, lang: str | None = None):
    try:
        segments = get_transcript(video_id, lang)
        return {"error": False, "data": segments}
    except ValueError as e:
        err = e.args[0]
        raise HTTPException(status_code=_http_status(err), detail=err)


@app.get("/api/languages/{video_id}")
async def api_languages(video_id: str):
    try:
        langs = get_languages(video_id)
        return {"error": False, "data": langs}
    except ValueError as e:
        err = e.args[0]
        raise HTTPException(status_code=_http_status(err), detail=err)


@app.get("/api/export/{video_id}")
async def api_export(video_id: str, format: str = Query("txt"), lang: str | None = None):
    try:
        content, mime_type = export_transcript(video_id, format, lang)
        filename = f"{video_id}.{format}"
        return PlainTextResponse(
            content=content,
            media_type=mime_type,
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    except ValueError as e:
        err = e.args[0]
        raise HTTPException(status_code=_http_status(err), detail=err)
