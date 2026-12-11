"""Agent tool for checking exact book availability in MongoDB."""

import re
from typing import Any, Dict
from bson import ObjectId
from bson.errors import InvalidId
from database.connection import get_db
from models.book_model import serialize_book


def check_book_availability(book_id: str = "", title: str = "") -> Dict[str, Any]:
    """Check total copies, available copies, borrowed copies, and availability status."""
    try:
        db = get_db()
        doc = None
        if book_id:
            try:
                doc = db.books.find_one({"_id": ObjectId(book_id)})
            except (InvalidId, TypeError):
                doc = None

        if not doc and title and title.strip():
            doc = db.books.find_one(
                {"title": {"$regex": re.escape(title.strip()), "$options": "i"}}
            )

        if not doc:
            return {
                "success": False,
                "data": None,
                "error": f"No matching book found for '{title or book_id}'.",
            }

        book = serialize_book(doc)
        return {
            "success": True,
            "data": {
                "book_id": book["id"],
                "title": book["title"],
                "author": book["author"],
                "total_copies": book["total_copies"],
                "available_copies": book["available_copies"],
                "borrowed_copies": book["borrowed_copies"],
                "availability_status": book["availability_status"],
                "is_available": book["is_available"],
                "book": book,
            },
            "error": None,
        }
    except Exception as exc:
        return {"success": False, "data": None, "error": str(exc)}
