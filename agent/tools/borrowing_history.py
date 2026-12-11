"""Agent tool for retrieving the authenticated student's borrowing history."""

from typing import Any, Dict
from services.borrowing_service import get_user_borrowing_history


def get_borrowing_history(user_id: str, status: str = "") -> Dict[str, Any]:
    """Retrieve borrowing records for the authenticated student."""
    try:
        if not user_id:
            return {"success": False, "data": None, "error": "Authentication required."}
        records = get_user_borrowing_history(user_id=user_id, status_filter=status)
        active = [r for r in records if r["status"] in ("active", "overdue")]
        returned = [r for r in records if r["status"] == "returned"]
        return {
            "success": True,
            "data": {
                "records": records,
                "total": len(records),
                "active_count": len(active),
                "returned_count": len(returned),
            },
            "error": None,
        }
    except Exception as exc:
        return {"success": False, "data": None, "error": str(exc)}
