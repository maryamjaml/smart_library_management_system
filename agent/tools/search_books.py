"""Agent tools for searching books, categories, popular books, and unavailable books."""

import re
from typing import Any, Dict, List
from pymongo import DESCENDING
from database.connection import get_db
from models.book_model import serialize_book


def search_books(
    query: str = "",
    category: str = "",
    author: str = "",
    isbn: str = "",
    only_unavailable: bool = False,
    limit: int = 8,
) -> Dict[str, Any]:
    """Search MongoDB books by title, author, ISBN, category, or keywords."""
    try:
        db = get_db()
        filters: Dict[str, Any] = {}
        and_clauses: List[Dict[str, Any]] = []

        if query and query.strip():
            # Split multi-word queries into keyword tokens or match full phrase
            clean_q = query.strip()
            escaped = re.escape(clean_q)
            regex = {"$regex": escaped, "$options": "i"}
            or_clauses = [
                {"title": regex},
                {"author": regex},
                {"isbn": regex},
                {"category": regex},
                {"description": regex},
            ]
            # Also match individual meaningful tokens if multi-word
            tokens = [t for t in re.split(r"\s+", clean_q) if len(t) >= 3]
            if len(tokens) > 1:
                for tok in tokens:
                    t_reg = {"$regex": re.escape(tok), "$options": "i"}
                    or_clauses.extend([{"title": t_reg}, {"category": t_reg}, {"description": t_reg}])
            and_clauses.append({"$or": or_clauses})

        if category and category.strip():
            and_clauses.append(
                {"category": {"$regex": re.escape(category.strip()), "$options": "i"}}
            )

        if author and author.strip():
            and_clauses.append(
                {"author": {"$regex": re.escape(author.strip()), "$options": "i"}}
            )

        if isbn and isbn.strip():
            and_clauses.append(
                {"isbn": {"$regex": re.escape(isbn.strip()), "$options": "i"}}
            )

        if only_unavailable:
            and_clauses.append({"available_copies": {"$lte": 0}})

        if and_clauses:
            filters = {"$and": and_clauses} if len(and_clauses) > 1 else and_clauses[0]

        docs = list(db.books.find(filters).sort("borrow_count", DESCENDING).limit(max(1, int(limit))))
        books = [serialize_book(d) for d in docs]

        return {
            "success": True,
            "data": {"books": books, "count": len(books)},
            "error": None,
        }
    except Exception as exc:
        return {"success": False, "data": None, "error": str(exc)}


def search_by_category(category: str, limit: int = 10) -> Dict[str, Any]:
    """Search books belonging to a specific category."""
    if not category or not category.strip():
        return {"success": False, "data": None, "error": "Category name is required."}
    return search_books(category=category.strip(), limit=limit)


def get_popular_books(limit: int = 6) -> Dict[str, Any]:
    """Retrieve the most frequently borrowed books from MongoDB."""
    try:
        db = get_db()
        docs = list(db.books.find({}).sort("borrow_count", DESCENDING).limit(max(1, int(limit))))
        books = [serialize_book(d) for d in docs]
        return {
            "success": True,
            "data": {"books": books, "count": len(books)},
            "error": None,
        }
    except Exception as exc:
        return {"success": False, "data": None, "error": str(exc)}
