"""Business logic wrapping youtube-transcript-api."""
import logging
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import (
    SRTFormatter,
    TextFormatter,
    JSONFormatter,
)
from youtube_transcript_api._errors import (
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable,
    TooManyRequests,
    NotTranslatable,
    TranslationLanguageNotAvailable,
    NoTranscriptAvailable,
)

logger = logging.getLogger(__name__)

# Map library exceptions to our error codes
ERROR_MAP = {
    VideoUnavailable: ("VIDEO_NOT_FOUND", "Couldn't find this video. Check the URL and try again."),
    TranscriptsDisabled: ("TRANSCRIPT_NOT_FOUND", "This video doesn't have subtitles or captions enabled."),
    NoTranscriptFound: ("TRANSCRIPT_NOT_FOUND", "No transcript available for this video."),
    NoTranscriptAvailable: ("TRANSCRIPT_NOT_FOUND", "No transcript available for this video."),
    TooManyRequests: ("RATE_LIMITED", "YouTube temporarily limited requests. Try again in a few minutes."),
}

FORMATTERS = {
    "srt": SRTFormatter(),
    "txt": TextFormatter(),
    "json": JSONFormatter(),
}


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
    try:
        languages = [lang] if lang else None
        kwargs = {"languages": languages} if languages else {}
        transcript = YouTubeTranscriptApi.get_transcript(video_id, **kwargs)
        if not transcript:
            raise ValueError({
                "error": True,
                "code": "EMPTY_TRANSCRIPT",
                "message": "Transcript is empty — this sometimes happens with auto-generated captions.",
            })
        return [
            {"text": s["text"], "start": s["start"], "duration": s["duration"]}
            for s in transcript
        ]
    except ValueError as e:
        err = e.args[0]
        if isinstance(err, dict) and err.get("error"):
            raise  # Our own contract ValueError — re-raise
        raise ValueError({
            "error": True,
            "code": "UNKNOWN",
            "message": str(e),
        })
    except (NotTranslatable, TranslationLanguageNotAvailable) as e:
        raise ValueError({
            "error": True,
            "code": "LANGUAGE_UNAVAILABLE",
            "message": str(e),
        })
    except tuple(ERROR_MAP.keys()) as e:
        code, message = ERROR_MAP[type(e)]
        raise ValueError({"error": True, "code": code, "message": message})
    except Exception as e:
        logger.exception("Unexpected error fetching transcript for %s", video_id)
        raise ValueError({
            "error": True,
            "code": "UNKNOWN",
            "message": "Something went wrong. Please try again.",
        })


def get_languages(video_id: str) -> list[dict]:
    """List available transcript languages for a video.

    Returns:
        list[dict]: [{"code": str, "name": str, "generated": bool}, ...]
    """
    try:
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
        langs = []
        seen = set()
        for t in transcript_list:
            code = t.language_code
            if code not in seen:
                seen.add(code)
                langs.append({
                    "code": code,
                    "name": t.language,
                    "generated": t.is_generated,
                })
        langs.sort(key=lambda x: (x["generated"], x["code"]))
        return langs
    except tuple(ERROR_MAP.keys()) as e:
        code, message = ERROR_MAP[type(e)]
        raise ValueError({"error": True, "code": code, "message": message})
    except Exception as e:
        logger.exception("Unexpected error listing languages for %s", video_id)
        raise ValueError({
            "error": True,
            "code": "UNKNOWN",
            "message": "Could not fetch language list.",
        })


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

    formatted = fmt.format_transcript(segments)

    mime_types = {
        "srt": "text/plain; charset=utf-8",
        "txt": "text/plain; charset=utf-8",
        "json": "application/json; charset=utf-8",
    }
    return formatted, mime_types.get(format, "text/plain")
