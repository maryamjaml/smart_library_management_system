"""User / Student document schema and serialization helpers."""

from datetime import datetime, timezone
from typing import Any, Dict, List


def serialize_user(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Convert a MongoDB user document to a safe JSON-serializable dict."""
    if not doc:
        return {}
    reg_date = doc.get("registration_date")
    if isinstance(reg_date, datetime):
        reg_date = reg_date.isoformat()

    return {
        "id": str(doc["_id"]),
        "student_id": doc.get("student_id", ""),
        "full_name": doc.get("full_name", ""),
        "email": doc.get("email", ""),
        "role": doc.get("role", "student"),
        "interests": doc.get("interests", []),
        "preferred_categories": doc.get("preferred_categories", []),
        "registration_date": reg_date,
    }


def build_user_document(
    student_id: str,
    full_name: str,
    email: str,
    password_hash: str,
    role: str = "student",
    interests: List[str] | None = None,
    preferred_categories: List[str] | None = None,
) -> Dict[str, Any]:
    """Create a validated user document for MongoDB insertion."""
    return {
        "student_id": student_id.strip().upper(),
        "full_name": full_name.strip(),
        "email": email.strip().lower(),
        "password_hash": password_hash,
        "role": role if role in ("student", "admin") else "student",
        "interests": [i.strip() for i in (interests or []) if i.strip()],
        "preferred_categories": [c.strip() for c in (preferred_categories or []) if c.strip()],
        "registration_date": datetime.now(timezone.utc),
    }
