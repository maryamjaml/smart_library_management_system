"""Agent tool for returning a borrowed book atomically."""

import re
from typing import Any, Dict
from bson import ObjectId
from database.connection import get_db
from services.borrowing_service import return_book_atomic


def return_book(
    user_id: str, borrowing_id: str = "", title: str = "", is_admin: bool = False
) -> Dict[str, Any]:
    """Return an active borrowed book for the authenticated student."""
    try:
        if not user_id:
            return {"success": False, "data": None, "error": "Authentication required."}

        resolved_id = borrowing_id
        if not resolved_id and title and title.strip():
            db = get_db()
            rec = db.borrowing_records.find_one(
                {
                    "user_id": ObjectId(user_id),
                    "return_date": None,
                    "book_title": {"$regex": re.escape(title.strip()), "$options": "i"},
                }
            )
            if not rec:
                return {
                    "success": False,
                    "data": None,
                    "error": f"No active borrowing record found for '{title}'.",
                }
            resolved_id = str(rec["_id"])

        if not resolved_id:
            return {
                "success": False,
                "data": None,
                "error": "Please specify the borrowing record or book title to return.",
            }

        record = return_book_atomic(
            borrowing_id=resolved_id, requesting_user_id=user_id, is_admin=is_admin
        )
        return {"success": True, "data": record, "error": None}
    except (ValueError, PermissionError) as exc:
        return {"success": False, "data": None, "error": str(exc)}
    except Exception as exc:
        return {"success": False, "data": None, "error": str(exc)}
