"""Borrowing and returning service with atomic MongoDB updates."""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
from bson import ObjectId
from bson.errors import InvalidId
from pymongo import DESCENDING, ReturnDocument
from config import Config
from database.connection import get_db
from models.borrowing_model import serialize_borrowing


def _to_oid(value: str) -> Optional[ObjectId]:
    try:
        return ObjectId(value)
    except (InvalidId, TypeError):
        return None


def borrow_book_atomic(user_id: str, book_id: str, days: int | None = None) -> Dict[str, Any]:
    """
    Borrow an available book atomically:
    - Verifies user and book exist.
    - Prevents duplicate active borrowing of the same book.
    - Enforces MAX_ACTIVE_BORROWS.
    - Atomically decrements available_copies only if > 0.
    - Creates borrowing record (rolls back decrement on failure).
    """
    user_oid = _to_oid(user_id)
    book_oid = _to_oid(book_id)
    if not user_oid or not book_oid:
        raise ValueError("Invalid user ID or book ID.")

    db = get_db()
    user = db.users.find_one({"_id": user_oid})
    if not user:
        raise ValueError("Authenticated student account not found.")

    book = db.books.find_one({"_id": book_oid})
    if not book:
        raise ValueError("Book not found.")

    # Prevent duplicate active borrowing of the same book
    existing_active = db.borrowing_records.find_one(
        {"user_id": user_oid, "book_id": book_oid, "return_date": None}
    )
    if existing_active:
        raise ValueError(f"You already have an active borrowing for '{book['title']}'.")

    # Enforce active borrowing limit
    active_count = db.borrowing_records.count_documents({"user_id": user_oid, "return_date": None})
    if active_count >= Config.MAX_ACTIVE_BORROWS:
        raise ValueError(
            f"Borrowing limit reached ({Config.MAX_ACTIVE_BORROWS} active books). Please return a book first."
        )

    # Atomic conditional decrement
    updated_book = db.books.find_one_and_update(
        {"_id": book_oid, "available_copies": {"$gt": 0}},
        {"$inc": {"available_copies": -1, "borrow_count": 1}},
        return_document=ReturnDocument.AFTER,
    )
    if not updated_book:
        raise ValueError(f"'{book['title']}' currently has no available copies.")

    borrow_days = max(1, int(days or Config.DEFAULT_BORROW_DAYS))
    now = datetime.now(timezone.utc)
    due_date = now + timedelta(days=borrow_days)

    record_doc = {
        "user_id": user_oid,
        "student_id": user.get("student_id", ""),
        "student_name": user.get("full_name", ""),
        "book_id": book_oid,
        "book_title": updated_book["title"],
        "book_author": updated_book["author"],
        "book_category": updated_book["category"],
        "borrow_date": now,
        "due_date": due_date,
        "return_date": None,
        "status": "active",
    }

    try:
        res = db.borrowing_records.insert_one(record_doc)
    except Exception:
        # Compensating rollback if insert fails
        db.books.update_one(
            {"_id": book_oid},
            {"$inc": {"available_copies": 1, "borrow_count": -1}},
        )
        raise

    created = db.borrowing_records.find_one({"_id": res.inserted_id})
    return serialize_borrowing(created)


def return_book_atomic(
    borrowing_id: str, requesting_user_id: str, is_admin: bool = False
) -> Dict[str, Any]:
    """
    Return a borrowed book atomically:
    - Verifies borrowing record and authorization.
    - Prevents double returns using atomic find_one_and_update on return_date=None.
    - Increments available_copies exactly once (clamped to total_copies).
    """
    rec_oid = _to_oid(borrowing_id)
    if not rec_oid:
        raise ValueError("Invalid borrowing record ID.")

    db = get_db()
    existing = db.borrowing_records.find_one({"_id": rec_oid})
    if not existing:
        raise ValueError("Borrowing record not found.")

    if not is_admin and str(existing["user_id"]) != str(requesting_user_id):
        raise PermissionError("You are not authorized to return another student's borrowing record.")

    if existing.get("return_date") is not None or existing.get("status") == "returned":
        raise ValueError("This book has already been returned.")

    now = datetime.now(timezone.utc)
    updated_rec = db.borrowing_records.find_one_and_update(
        {"_id": rec_oid, "return_date": None},
        {"$set": {"status": "returned", "return_date": now}},
        return_document=ReturnDocument.AFTER,
    )
    if not updated_rec:
        raise ValueError("This book has already been returned.")

    # Increment available_copies safely without exceeding total_copies
    book = db.books.find_one({"_id": existing["book_id"]})
    if book and int(book.get("available_copies", 0)) < int(book.get("total_copies", 0)):
        db.books.update_one(
            {
                "_id": existing["book_id"],
                "$expr": {"$lt": ["$available_copies", "$total_copies"]},
            },
            {"$inc": {"available_copies": 1}},
        )

    return serialize_borrowing(updated_rec)


def get_user_borrowing_history(user_id: str, status_filter: str = "") -> List[Dict[str, Any]]:
    """Return all borrowing records for the authenticated user."""
    user_oid = _to_oid(user_id)
    if not user_oid:
        return []
    db = get_db()
    docs = list(db.borrowing_records.find({"user_id": user_oid}).sort("borrow_date", DESCENDING))
    records = [serialize_borrowing(d) for d in docs]
    if status_filter and status_filter != "all":
        records = [r for r in records if r["status"] == status_filter]
    return records


def list_all_borrowings(status_filter: str = "") -> List[Dict[str, Any]]:
    """Return all borrowing records (Admin only)."""
    db = get_db()
    docs = list(db.borrowing_records.find({}).sort("borrow_date", DESCENDING))
    records = [serialize_borrowing(d) for d in docs]
    if status_filter and status_filter != "all":
        records = [r for r in records if r["status"] == status_filter]
    return records


def get_overdue_borrowings() -> List[Dict[str, Any]]:
    """Return all overdue borrowing records."""
    db = get_db()
    now = datetime.now(timezone.utc)
    docs = list(
        db.borrowing_records.find({"return_date": None, "due_date": {"$lt": now}}).sort(
            "due_date", DESCENDING
        )
    )
    return [serialize_borrowing(d) for d in docs]
