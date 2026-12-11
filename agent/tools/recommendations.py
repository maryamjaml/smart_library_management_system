"""Agent tool for personalized book recommendations."""

import re
from typing import Any, Dict, List
from bson import ObjectId
from bson.errors import InvalidId
from pymongo import DESCENDING
from database.connection import get_db
from models.book_model import serialize_book


def recommend_books(user_id: str, topic: str = "", limit: int = 5) -> Dict[str, Any]:
    """
    Recommend books based on:
    - Requested topic/keywords
    - Student interests and preferred categories
    - Previous borrowing history categories (excluding already-active books)
    - Popularity fallback
    """
    try:
        db = get_db()
        user = None
        if user_id:
            try:
                user = db.users.find_one({"_id": ObjectId(user_id)})
            except (InvalidId, TypeError):
                user = None

        borrowed_book_ids = set()
        borrowed_categories: List[str] = []
        if user:
            history = list(db.borrowing_records.find({"user_id": user["_id"]}))
            for rec in history:
                borrowed_book_ids.add(rec["book_id"])
                if rec.get("book_category"):
                    borrowed_categories.append(rec["book_category"])

        target_categories = list(
            dict.fromkeys(
                (user.get("preferred_categories", []) if user else []) + borrowed_categories
            )
        )
        interests = user.get("interests", []) if user else []

        query_filters: Dict[str, Any] = {"available_copies": {"$gt": 0}}
        or_clauses: List[Dict[str, Any]] = []

        if topic and topic.strip():
            t_reg = {"$regex": re.escape(topic.strip()), "$options": "i"}
            or_clauses.extend(
                [{"title": t_reg}, {"category": t_reg}, {"description": t_reg}]
            )

        if target_categories and not topic:
            or_clauses.append({"category": {"$in": target_categories}})

        if interests and not topic:
            for kw in interests[:5]:
                kw_reg = {"$regex": re.escape(kw), "$options": "i"}
                or_clauses.extend([{"title": kw_reg}, {"description": kw_reg}, {"category": kw_reg}])

        if or_clauses:
            query_filters["$or"] = or_clauses

        if borrowed_book_ids:
            query_filters["_id"] = {"$nin": list(borrowed_book_ids)}

        docs = list(
            db.books.find(query_filters).sort("borrow_count", DESCENDING).limit(max(1, int(limit)))
        )

        # Fallback to popular available books if personalized filter returned too few
        if len(docs) < 3:
            seen_ids = {d["_id"] for d in docs} | borrowed_book_ids
            extra = list(
                db.books.find(
                    {"available_copies": {"$gt": 0}, "_id": {"$nin": list(seen_ids)}}
                )
                .sort("borrow_count", DESCENDING)
                .limit(max(1, int(limit)) - len(docs))
            )
            docs.extend(extra)

        books = [serialize_book(d) for d in docs]
        return {
            "success": True,
            "data": {
                "books": books,
                "count": len(books),
                "based_on_categories": target_categories,
                "based_on_interests": interests,
                "topic": topic,
            },
            "error": None,
        }
    except Exception as exc:
        return {"success": False, "data": None, "error": str(exc)}
