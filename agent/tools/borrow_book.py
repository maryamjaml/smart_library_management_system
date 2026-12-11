"""Agent tool for borrowing an available book atomically."""

import re
from typing import Any, Dict
from database.connection import get_db
from services.borrowing_service import borrow_book_atomic


def borrow_book(user_id: str, book_id: str = "", title: str = "") -> Dict[str, Any]:
    """Borrow an available book for the authenticated student."""
    try:
        if not user_id:
            return {"success": False, "data": None, "error": "Authentication required."}

        resolved_book_id = book_id
        if not resolved_book_id and title and title.strip():
            db = get_db()
            doc = db.books.find_one(
                {"title": {"$regex": re.escape(title.strip()), "$options": "i"}}
            )
            if not doc:
                return {
                    "success": False,
                    "data": None,
                    "error": f"Could not find a book matching '{title}'.",
                }
            resolved_book_id = str(doc["_id"])

        if not resolved_book_id:
            return {
                "success": False,
                "data": None,
                "error": "Please specify which book you want to borrow.",
            }

        record = borrow_book_atomic(user_id=user_id, book_id=resolved_book_id)
        return {"success": True, "data": record, "error": None}
    except ValueError as exc:
        return {"success": False, "data": None, "error": str(exc)}
    except Exception as exc:
        return {"success": False, "data": None, "error": str(exc)}
