"""Agent tool for retrieving overdue borrowing records (Admin only)."""

from typing import Any, Dict
from services.borrowing_service import get_overdue_borrowings


def get_overdue_books(user_role: str = "student") -> Dict[str, Any]:
    """Retrieve overdue borrowing records for authorized administrators."""
    if user_role != "admin":
        return {
            "success": False,
            "data": None,
            "error": "Administrator permissions are required to view all overdue books.",
        }
    try:
        records = get_overdue_borrowings()
        return {
            "success": True,
            "data": {"records": records, "count": len(records)},
            "error": None,
        }
    except Exception as exc:
        return {"success": False, "data": None, "error": str(exc)}
