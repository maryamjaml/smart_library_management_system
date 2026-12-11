"""Shared authentication and role-based access control helpers."""

from functools import wraps
from bson import ObjectId
from flask import jsonify
from flask_jwt_extended import get_jwt, get_jwt_identity, verify_jwt_in_request
from database.connection import get_db
from models.user_model import serialize_user


def get_authenticated_user():
    """Fetch the current user document from MongoDB using the verified JWT identity."""
    user_id = get_jwt_identity()
    if not user_id or not ObjectId.is_valid(user_id):
        return None
    db = get_db()
    doc = db.users.find_one({"_id": ObjectId(user_id)})
    return serialize_user(doc) if doc else None


def admin_required(fn):
    """Decorator enforcing JWT authentication and 'admin' role."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        claims = get_jwt()
        if claims.get("role") != "admin":
            return jsonify({"error": "Administrator access required."}), 403
        return fn(*args, **kwargs)
    return wrapper
