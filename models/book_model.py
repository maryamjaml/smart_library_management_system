"""Book document schema and serialization helpers."""

from datetime import datetime, timezone
from typing import Any, Dict


DEFAULT_COVER_URL = "/static/images/default-book.svg"


def serialize_book(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Convert a MongoDB book document to a JSON-serializable dict."""
    if not doc:
        return {}
    total_copies = int(doc.get("total_copies", 0))
    available_copies = int(doc.get("available_copies", 0))
    borrowed_copies = max(0, total_copies - available_copies)

    created_date = doc.get("created_date")
    if isinstance(created_date, datetime):
        created_date = created_date.isoformat()

    if available_copies <= 0:
        status = "Unavailable"
    elif available_copies <= 2:
        status = "Low Stock"
    else:
        status = "Available"

    return {
        "id": str(doc["_id"]),
        "title": doc.get("title", ""),
        "author": doc.get("author", ""),
        "isbn": doc.get("isbn", ""),
        "category": doc.get("category", "General"),
        "description": doc.get("description", ""),
        "publisher": doc.get("publisher", ""),
        "publication_year": int(doc.get("publication_year", 2024)),
        "cover_image_url": doc.get("cover_image_url") or DEFAULT_COVER_URL,
        "total_copies": total_copies,
        "available_copies": available_copies,
        "borrowed_copies": borrowed_copies,
        "borrow_count": int(doc.get("borrow_count", 0)),
        "availability_status": status,
        "is_available": available_copies > 0,
        "created_date": created_date,
    }


def build_book_document(data: Dict[str, Any]) -> Dict[str, Any]:
    """Build a clean book document for MongoDB insertion."""
    total_copies = max(1, int(data.get("total_copies", 1)))
    available_copies = data.get("available_copies")
    if available_copies is None:
        available_copies = total_copies
    else:
        available_copies = max(0, min(total_copies, int(available_copies)))

    return {
        "title": str(data["title"]).strip(),
        "author": str(data["author"]).strip(),
        "isbn": str(data["isbn"]).strip(),
        "category": str(data["category"]).strip(),
        "description": str(data.get("description", "")).strip(),
        "publisher": str(data.get("publisher", "Academic Press")).strip(),
        "publication_year": int(data.get("publication_year", 2024)),
        "cover_image_url": str(data.get("cover_image_url") or DEFAULT_COVER_URL).strip(),
        "total_copies": total_copies,
        "available_copies": available_copies,
        "borrow_count": int(data.get("borrow_count", 0)),
        "created_date": data.get("created_date") or datetime.now(timezone.utc),
    }
