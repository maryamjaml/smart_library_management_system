"""Borrowing record document schema and serialization helpers."""

from datetime import datetime, timezone
from typing import Any, Dict


def compute_effective_status(doc: Dict[str, Any], now: datetime | None = None) -> str:
    """Return 'returned', 'overdue', or 'active' based on return_date and due_date."""
    status = doc.get("status", "active")
    if status == "returned" or doc.get("return_date") is not None:
        return "returned"
    due_date = doc.get("due_date")
    if isinstance(due_date, datetime):
        ref_now = now or datetime.now(timezone.utc)
        if due_date.tzinfo is None:
            due_date = due_date.replace(tzinfo=timezone.utc)
        if ref_now > due_date:
            return "overdue"
    return "active"


def serialize_borrowing(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Convert a MongoDB borrowing_records document to a JSON-serializable dict."""
    if not doc:
        return {}

    def _fmt(val):
        return val.isoformat() if isinstance(val, datetime) else val

    effective_status = compute_effective_status(doc)

    return {
        "id": str(doc["_id"]),
        "user_id": str(doc.get("user_id", "")),
        "student_id": doc.get("student_id", ""),
        "student_name": doc.get("student_name", ""),
        "book_id": str(doc.get("book_id", "")),
        "book_title": doc.get("book_title", ""),
        "book_author": doc.get("book_author", ""),
        "book_category": doc.get("book_category", ""),
        "borrow_date": _fmt(doc.get("borrow_date")),
        "due_date": _fmt(doc.get("due_date")),
        "return_date": _fmt(doc.get("return_date")),
        "status": effective_status,
    }
