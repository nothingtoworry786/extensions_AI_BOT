"""Utility helper functions."""
import re
import hashlib
import uuid
from datetime import datetime, timedelta
from typing import Optional, Any
import json


def slugify(text: str) -> str:
    """Convert text to URL-friendly slug."""
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[\s_]+', '-', text)
    text = re.sub(r'-+', '-', text)
    return text.strip('-')


def hash_text(text: str) -> str:
    """Create a SHA-256 hash of text."""
    return hashlib.sha256(text.encode()).hexdigest()


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> list[str]:
    """Split text into overlapping chunks for embedding."""
    if not text:
        return []

    chunks = []
    start = 0
    text_len = len(text)

    while start < text_len:
        end = start + chunk_size
        if end >= text_len:
            chunks.append(text[start:])
            break

        # Try to break at a sentence boundary
        chunk = text[start:end]
        last_period = chunk.rfind('.')
        last_newline = chunk.rfind('\n')

        split_at = max(last_period, last_newline)
        if split_at > chunk_size // 2:
            end = start + split_at + 1
            chunks.append(text[start:end])
        else:
            chunks.append(chunk)

        start = end - overlap

    return chunks


def extract_urls(text: str) -> list[str]:
    """Extract URLs from text."""
    url_pattern = r'https?://(?:[-\w.]|(?:%[\da-fA-F]{2}))+(?:/[-\w$.+!*\'(),;:@&=?/~#%]*)?'
    return re.findall(url_pattern, text)


def sanitize_html(text: str) -> str:
    """Remove HTML tags from text."""
    return re.sub(r'<[^>]+>', '', text)


def truncate_text(text: str, max_length: int = 500) -> str:
    """Truncate text to max_length, adding ellipsis if needed."""
    if len(text) <= max_length:
        return text
    return text[:max_length].rsplit(' ', 1)[0] + '...'


def parse_json_safe(text: str) -> Optional[Any]:
    """Safely parse JSON string, returning None on failure."""
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return None


def generate_id() -> str:
    """Generate a unique ID."""
    return str(uuid.uuid4())


def now_utc() -> datetime:
    """Get current UTC datetime."""
    return datetime.utcnow()
