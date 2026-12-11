"""Agent tool for retrieving the authenticated student's profile."""

from typing import Any, Dict
from bson import ObjectId
from bson.errors import InvalidId
from database.connection import get_db
from models.user_model import serialize_user


def get_student_profile(user_id: str) -> Dict[str, Any]:
    """Retrieve student ID, name, email, interests, and preferred categories."""
    try:
        if not user_id:
            return {"success": False, "data": None, "error": "Authentication required."}
        db = get_db()
        try:
            oid = ObjectId(user_id)
        except (InvalidId, TypeError):
            return {"success": False, "data": None, "error": "Invalid user ID."}

        doc = db.users.find_one({"_id": oid})
        if not doc:
            return {"success": False, "data": None, "error": "Student profile not found."}

        return {"success": True, "data": serialize_user(doc), "error": None}
    except Exception as exc:
        return {"success": False, "data": None, "error": str(exc)}
