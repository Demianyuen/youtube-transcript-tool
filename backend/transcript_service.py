"""Business logic wrapping yt-dlp for YouTube transcript extraction.

youtube-transcript-api v1.2.4 is broken — YouTube's api/timedtext endpoint returns
empty XML bodies. yt-dlp uses the JSON3 format (ext: json3) on the same endpoint,
which YouTube still serves correctly.
"""
import json
import logging
import urllib.request
import urllib.error
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError, ExtractorError

logger = logging.getLogger(__name__)

YDL_OPTS = {
    "quiet": True,
    "no_warnings": True,
    "skip_download": True,
    "extract_flat": False,
}


def _http_get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _parse_json3_events(data: dict) -> list[dict]:
    """Parse JSON3 subtitle format into segment dicts.

    JSON3 structure: {"events": [{"tStartMs": int, "dDurationMs": int,
    "segs": [{"utf8": str}]}]}  — times are in milliseconds.
    """
    segments = []
    for event in data.get("events", []):
        start = event.get("tStartMs", 0) / 1000.0
        duration = event.get("dDurationMs", 0) / 1000.0
        text = "".join(seg.get("utf8", "") for seg in event.get("segs", []))
        if text.strip():
            segments.append({"text": text, "start": start, "duration": duration})
    return segments


def _extract_info(video_id: str) -> dict:
    url = f"https://www.youtube.com/watch?v={video_id}"
    try:
        with YoutubeDL(YDL_OPTS) as ydl:
            return ydl.extract_info(url, download=False)
    except DownloadError:
        raise ValueError({
            "error": True,
            "code": "VIDEO_NOT_FOUND",
            "message": "Couldn't find this video. Check the URL and try again.",
        })
    except ExtractorError:
        raise ValueError({
            "error": True,
            "code": "VIDEO_NOT_FOUND",
            "message": "Couldn't find this video. Check the URL and try again.",
        })


def _pick_subtitle_url(info: dict, lang: str | None) -> tuple[str, str] | None:
    """Find a JSON3 subtitle URL for the requested language.

    Returns (url, lang_code) or None.
    Prefers manual subtitles over auto-generated.
    """
    for source in ("subtitles", "automatic_captions"):
        tracks = info.get(source) or {}
        if not tracks:
            continue
        available = list(tracks.keys())
        if not available:
            continue
        picked = lang if (lang and lang in available) else available[0]
        if not picked or picked not in tracks:
            continue
        for entry in tracks[picked]:
            if entry.get("ext") == "json3":
                return entry["url"], picked
        # Fallback: first format available
        if tracks[picked]:
            return tracks[picked][0]["url"], picked
    return None


def get_transcript(video_id: str, lang: str | None = None):
    """Fetch transcript segments for a video.

    Args:
        video_id: 11-char YouTube video ID
        lang: Optional language code (e.g. 'zh-Hant', 'en', 'ja')

    Returns:
        list[dict]: [{"text": str, "start": float, "duration": float}, ...]

    Raises:
        ValueError: With {"error": True, "code": ..., "message": ...}
    """
    info = _extract_info(video_id)

    result = _pick_subtitle_url(info, lang)
    if not result:
        raise ValueError({
            "error": True,
            "code": "TRANSCRIPT_NOT_FOUND",
            "message": "No transcript available for this video.",
        })

    url, __ = result

    try:
        data = _http_get_json(url)
    except urllib.error.HTTPError as e:
        if e.code == 429:
            raise ValueError({
                "error": True,
                "code": "RATE_LIMITED",
                "message": "YouTube temporarily limited requests. Try again in a few minutes.",
            })
        raise ValueError({
            "error": True,
            "code": "TRANSCRIPT_FETCH_ERROR",
            "message": f"Failed to fetch transcript (HTTP {e.code}).",
        })
    except urllib.error.URLError as e:
        raise ValueError({
            "error": True,
            "code": "TRANSCRIPT_FETCH_ERROR",
            "message": "Failed to connect to YouTube's subtitle server.",
        })

    segments = _parse_json3_events(data)
    if not segments:
        raise ValueError({
            "error": True,
            "code": "EMPTY_TRANSCRIPT",
            "message": "Transcript is empty — this sometimes happens with auto-generated captions.",
        })

    return segments


def get_languages(video_id: str) -> list[dict]:
    """List available transcript languages for a video.

    Returns:
        list[dict]: [{"code": str, "name": str, "generated": bool}, ...]
    """
    info = _extract_info(video_id)

    langs = []
    seen = set()

    for source, generated in [("subtitles", False), ("automatic_captions", True)]:
        for code, entries in (info.get(source) or {}).items():
            if code not in seen:
                seen.add(code)
                name = entries[0].get("name", code) if entries else code
                langs.append({"code": code, "name": name, "generated": generated})

    langs.sort(key=lambda x: (x["generated"], x["code"]))
    return langs


# ── Formatters ──────────────────────────────────────────────────────────────

def _ts(seconds: float) -> str:
    """Seconds → SRT timestamp (HH:MM:SS,mmm)."""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds - int(seconds)) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _format_srt(segments: list[dict]) -> str:
    lines = []
    for i, seg in enumerate(segments, 1):
        start = _ts(seg["start"])
        end = _ts(seg["start"] + seg["duration"])
        lines.append(f"{i}\n{start} --> {end}\n{seg['text']}\n")
    return "\n".join(lines)


def _format_txt(segments: list[dict]) -> str:
    return "\n".join(seg["text"] for seg in segments)


def _format_json(segments: list[dict]) -> str:
    return json.dumps(segments, ensure_ascii=False, indent=2)


FORMATTERS = {
    "srt": _format_srt,
    "txt": _format_txt,
    "json": _format_json,
}


def export_transcript(video_id: str, format: str = "txt", lang: str | None = None) -> tuple[str, str]:
    """Fetch and format transcript for download.

    Returns:
        tuple[str, str]: (formatted_content, mime_type)
    """
    fmt = FORMATTERS.get(format)
    if not fmt:
        raise ValueError({
            "error": True,
            "code": "INVALID_FORMAT",
            "message": f"Unsupported format: {format}. Use srt, txt, or json.",
        })

    segments = get_transcript(video_id, lang)
    content = fmt(segments)

    mime_types = {
        "srt": "text/plain; charset=utf-8",
        "txt": "text/plain; charset=utf-8",
        "json": "application/json; charset=utf-8",
    }
    return content, mime_types.get(format, "text/plain")
