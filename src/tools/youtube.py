"""
YouTube transcript extraction tool.

Fetches the transcript/captions from any YouTube video given its URL or ID.
Uses the youtube-transcript-api library (no YouTube API key needed).

JD Coverage: "Integrate Claude with APIs and enterprise systems"
"""
import re
from youtube_transcript_api import YouTubeTranscriptApi


def extract_video_id(url_or_id: str) -> str:
    """Extract YouTube video ID from various URL formats or a plain ID."""
    patterns = [
        r"(?:v=|/v/|youtu\.be/|/shorts/|/embed/|/live/)([a-zA-Z0-9_-]{11})",
        r"^([a-zA-Z0-9_-]{11})$",
    ]
    for pattern in patterns:
        match = re.search(pattern, url_or_id.strip())
        if match:
            return match.group(1)
    raise ValueError(f"Could not extract video ID from: {url_or_id}")


def get_transcript(url_or_id: str, language: str = "en") -> dict:
    """Fetch transcript for a YouTube video.

    Strategy: try requested language first, then English, then any available language.

    Returns:
        {
            "video_id": str,
            "transcript": str,
            "segments": list[dict],
            "duration_seconds": float,
            "word_count": int,
            "language": str
        }
    """
    video_id = extract_video_id(url_or_id)
    api = YouTubeTranscriptApi()
    detected_lang = language

    try:
        result = api.fetch(video_id, languages=[language, "en"])
    except Exception:
        try:
            transcript_list = api.list(video_id)
            available = list(transcript_list)
            if not available:
                raise RuntimeError(f"No transcripts available for {video_id}")
            best = available[0]
            detected_lang = best.language_code
            result = api.fetch(video_id, languages=[detected_lang])
        except RuntimeError:
            raise
        except Exception as e:
            raise RuntimeError(f"Could not fetch transcript for {video_id}: {e}")

    segments = [
        {"text": s.text, "start": s.start, "duration": s.duration}
        for s in result
    ]

    full_text = " ".join(seg["text"] for seg in segments)
    duration = segments[-1]["start"] + segments[-1].get("duration", 0) if segments else 0

    return {
        "video_id": video_id,
        "transcript": full_text,
        "segments": segments,
        "duration_seconds": round(duration, 1),
        "word_count": len(full_text.split()),
        "language": detected_lang,
    }


SAMPLE_TRANSCRIPT = {
    "video_id": "demo_sample",
    "transcript": (
        "Today we're going to talk about the future of artificial intelligence "
        "and how it's transforming every industry. First, let's discuss large language models. "
        "These models like Claude and GPT have revolutionized how we interact with computers. "
        "They can understand context, generate human-like text, and even write code. "
        "The key breakthrough was the transformer architecture introduced in 2017. "
        "Second, let's talk about AI agents. An AI agent is not just a chatbot. "
        "It can make decisions, use tools, and complete complex tasks autonomously. "
        "For example, an agent can read your emails, schedule meetings, and draft responses. "
        "Third, the rise of multi-agent systems. Instead of one AI doing everything, "
        "you have specialized agents working together. One agent researches, another writes, "
        "another edits. This is how enterprise AI workflows are being built today. "
        "Fourth, RAG or Retrieval-Augmented Generation. This technique lets AI access "
        "your company's private data by searching a vector database before generating answers. "
        "It dramatically reduces hallucinations and makes AI actually useful for business. "
        "Fifth, the automation revolution. Companies are replacing manual workflows with "
        "AI-powered pipelines. From customer support to content creation to code review, "
        "AI agents are handling tasks that used to require human teams. "
        "The companies that adopt AI automation fastest will have a massive competitive advantage. "
        "To wrap up, the three skills you need in 2025: prompt engineering, "
        "understanding agent architectures, and knowing how to integrate AI with real business tools. "
        "Thanks for watching. Like and subscribe for more AI content."
    ),
    "segments": [],
    "duration_seconds": 480.0,
    "word_count": 230,
}
