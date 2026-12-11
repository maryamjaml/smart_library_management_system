"""Book and category management service."""

import re
from typing import Any, Dict, List, Optional
from bson import ObjectId
from bson.errors import InvalidId
from pymongo import ASCENDING, DESCENDING
from pymongo.errors import DuplicateKeyError
from database.connection import get_db
from models.book_model import build_book_document, serialize_book


def _to_oid(value: str) -> Optional[ObjectId]:
    try:
        return ObjectId(value)
    except (InvalidId, TypeError):
        return None


def list_books(
    query: str = "",
    category: str = "",
    availability: str = "",
    sort_by: str = "newest",
    page: int = 1,
    per_page: int = 12,
) -> Dict[str, Any]:
    """Search, filter, sort, and paginate books from MongoDB."""
    db = get_db()
    filters: Dict[str, Any] = {}

    if query and query.strip():
        escaped = re.escape(query.strip())
        regex = {"$regex": escaped, "$options": "i"}
        filters["$or"] = [
            {"title": regex},
            {"author": regex},
            {"isbn": regex},
            {"category": regex},
            {"description": regex},
        ]

    if category and category.strip() and category.strip().lower() != "all":
        filters["category"] = {"$regex": f"^{re.escape(category.strip())}$", "$options": "i"}

    if availability == "available":
        filters["available_copies"] = {"$gt": 0}
    elif availability == "unavailable":
        filters["available_copies"] = {"$lte": 0}

    sort_map = {
        "newest": [("created_date", DESCENDING)],
        "title_asc": [("title", ASCENDING)],
        "title_desc": [("title", DESCENDING)],
        "popular": [("borrow_count", DESCENDING)],
        "available_desc": [("available_copies", DESCENDING)],
    }
    sort_spec = sort_map.get(sort_by, [("created_date", DESCENDING)])

    page = max(1, int(page))
    per_page = max(1, min(100, int(per_page)))
    skip = (page - 1) * per_page

    total = db.books.count_documents(filters)
    cursor = db.books.find(filters).sort(sort_spec).skip(skip).limit(per_page)
    items = [serialize_book(doc) for doc in cursor]

    return {
        "items": items,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": max(1, (total + per_page - 1) // per_page),
    }


def get_book_by_id(book_id: str) -> Optional[Dict[str, Any]]:
    """Return a single serialized book by ObjectId string."""
    oid = _to_oid(book_id)
    if not oid:
        return None
    db = get_db()
    doc = db.books.find_one({"_id": oid})
    return serialize_book(doc) if doc else None


def create_book(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate and insert a new book into MongoDB."""
    required = ["title", "author", "isbn", "category"]
    missing = [f for f in required if not str(data.get(f, "")).strip()]
    if missing:
        raise ValueError(f"Missing required fields: {', '.join(missing)}")

    total_copies = int(data.get("total_copies", 1))
    if total_copies < 1:
        raise ValueError("total_copies must be at least 1.")

    available_copies = data.get("available_copies")
    if available_copies is not None and (int(available_copies) < 0 or int(available_copies) > total_copies):
        raise ValueError("available_copies must be between 0 and total_copies.")

    doc = build_book_document(data)
    db = get_db()
    try:
        res = db.books.insert_one(doc)
    except DuplicateKeyError as exc:
        raise ValueError(f"A book with ISBN '{doc['isbn']}' already exists.") from exc

    # Ensure category exists in categories collection
    db.categories.update_one(
        {"name": doc["category"]},
        {"$setOnInsert": {"name": doc["category"], "description": "", "color": "#8b5cf6"}},
        upsert=True,
    )
    created = db.books.find_one({"_id": res.inserted_id})
    return serialize_book(created)


def update_book(book_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing book while enforcing copy count invariants."""
    oid = _to_oid(book_id)
    if not oid:
        raise ValueError("Invalid book ID.")

    db = get_db()
    existing = db.books.find_one({"_id": oid})
    if not existing:
        raise ValueError("Book not found.")

    updates: Dict[str, Any] = {}
    for field in ("title", "author", "isbn", "category", "description", "publisher", "cover_image_url"):
        if field in data and data[field] is not None:
            val = str(data[field]).strip()
            if field in ("title", "author", "isbn", "category") and not val:
                raise ValueError(f"{field} cannot be empty.")
            updates[field] = val

    if "publication_year" in data and data["publication_year"] is not None:
        updates["publication_year"] = int(data["publication_year"])

    total_copies = int(data.get("total_copies", existing["total_copies"]))
    available_copies = int(data.get("available_copies", existing["available_copies"]))

    if total_copies < 1:
        raise ValueError("total_copies must be at least 1.")
    if available_copies < 0 or available_copies > total_copies:
        raise ValueError("available_copies must be between 0 and total_copies.")

    active_borrows = db.borrowing_records.count_documents({"book_id": oid, "return_date": None})
    if total_copies < active_borrows:
        raise ValueError(
            f"Cannot reduce total_copies below {active_borrows} currently borrowed copies."
        )

    updates["total_copies"] = total_copies
    updates["available_copies"] = available_copies

    try:
        db.books.update_one({"_id": oid}, {"$set": updates})
    except DuplicateKeyError as exc:
        raise ValueError("Another book with that ISBN already exists.") from exc

    updated = db.books.find_one({"_id": oid})
    return serialize_book(updated)


def delete_book(book_id: str) -> bool:
    """Delete a book if it has no active borrowing records."""
    oid = _to_oid(book_id)
    if not oid:
        raise ValueError("Invalid book ID.")

    db = get_db()
    existing = db.books.find_one({"_id": oid})
    if not existing:
        raise ValueError("Book not found.")

    active_count = db.borrowing_records.count_documents({"book_id": oid, "return_date": None})
    if active_count > 0:
        raise ValueError(
            f"Cannot delete '{existing['title']}' because {active_count} copy/copies are currently borrowed."
        )

    res = db.books.delete_one({"_id": oid})
    return res.deleted_count == 1


def list_categories() -> List[Dict[str, Any]]:
    """Return all categories along with book counts."""
    db = get_db()
    cats = list(db.categories.find({}).sort("name", ASCENDING))
    counts_cursor = db.books.aggregate([{"$group": {"_id": "$category", "count": {"$sum": 1}}}])
    counts_map = {c["_id"]: c["count"] for c in counts_cursor}

    result = []
    for c in cats:
        result.append(
            {
                "id": str(c["_id"]),
                "name": c["name"],
                "description": c.get("description", ""),
                "color": c.get("color", "#8b5cf6"),
                "book_count": counts_map.get(c["name"], 0),
            }
        )
    return result


def create_category(name: str, description: str = "", color: str = "#8b5cf6") -> Dict[str, Any]:
    """Create a new book category."""
    clean_name = name.strip()
    if not clean_name:
        raise ValueError("Category name is required.")
    db = get_db()
    try:
        res = db.categories.insert_one(
            {"name": clean_name, "description": description.strip(), "color": color.strip() or "#8b5cf6"}
        )
    except DuplicateKeyError as exc:
        raise ValueError(f"Category '{clean_name}' already exists.") from exc
    doc = db.categories.find_one({"_id": res.inserted_id})
    return {
        "id": str(doc["_id"]),
        "name": doc["name"],
        "description": doc.get("description", ""),
        "color": doc.get("color", "#8b5cf6"),
        "book_count": 0,
    }
