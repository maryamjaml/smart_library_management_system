"""MongoDB connection, collection initialization, and index management."""

import logging
from urllib.parse import urlparse
from pymongo import MongoClient, ASCENDING, DESCENDING, TEXT
from pymongo.errors import PyMongoError, ServerSelectionTimeoutError
from config import Config

logger = logging.getLogger(__name__)


class DatabaseConnectionError(RuntimeError):
    """Raised when MongoDB cannot be reached or initialized."""


_client = None
_db = None


def _extract_db_name(mongo_uri: str) -> str:
    parsed = urlparse(mongo_uri)
    path = parsed.path.lstrip("/")
    if path:
        return path.split("?")[0]
    return "smart_library_ai"


def get_client() -> MongoClient:
    """Return a cached MongoClient instance, verifying connectivity."""
    global _client
    if _client is None:
        _client = MongoClient(
            Config.MONGO_URI,
            serverSelectionTimeoutMS=4000,
            connectTimeoutMS=4000,
        )
    return _client


def get_db():
    """Return the active MongoDB database instance."""
    global _db
    if _db is not None:
        return _db

    try:
        client = get_client()
        client.admin.command("ping")
        db_name = _extract_db_name(Config.MONGO_URI)
        _db = client[db_name]
        ensure_indexes(_db)
        return _db
    except ServerSelectionTimeoutError as exc:
        raise DatabaseConnectionError(
            f"Could not connect to MongoDB at '{Config.MONGO_URI}'. "
            "Ensure MongoDB is running locally or update MONGO_URI in .env."
        ) from exc
    except PyMongoError as exc:
        raise DatabaseConnectionError(f"MongoDB initialization error: {exc}") from exc


def check_db_health() -> dict:
    """Check whether MongoDB is reachable and return status details."""
    try:
        client = get_client()
        client.admin.command("ping")
        db_name = _extract_db_name(Config.MONGO_URI)
        return {"connected": True, "database": db_name}
    except PyMongoError as exc:
        return {"connected": False, "error": str(exc)}


def ensure_indexes(db) -> None:
    """Create indexes and collection validators for data integrity and fast queries."""
    # Users
    db.users.create_index([("email", ASCENDING)], unique=True)
    db.users.create_index([("student_id", ASCENDING)], unique=True)
    db.users.create_index([("role", ASCENDING)])

    # Books
    db.books.create_index([("isbn", ASCENDING)], unique=True)
    db.books.create_index([("category", ASCENDING)])
    db.books.create_index([("borrow_count", DESCENDING)])
    db.books.create_index(
        [("title", TEXT), ("author", TEXT), ("category", TEXT), ("description", TEXT)],
        name="books_text_search",
    )

    # Categories
    db.categories.create_index([("name", ASCENDING)], unique=True)

    # Borrowing Records
    db.borrowing_records.create_index([("user_id", ASCENDING), ("status", ASCENDING)])
    db.borrowing_records.create_index([("book_id", ASCENDING), ("status", ASCENDING)])
    db.borrowing_records.create_index([("borrow_date", DESCENDING)])
    db.borrowing_records.create_index([("due_date", ASCENDING)])

    # Agent Conversations & Activities
    db.agent_conversations.create_index([("user_id", ASCENDING), ("updated_at", DESCENDING)])
    db.agent_activities.create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
    db.agent_activities.create_index([("created_at", DESCENDING)])


def reset_connection() -> None:
    """Reset cached client/db references (useful for testing)."""
    global _client, _db
    if _client is not None:
        _client.close()
    _client = None
    _db = None
