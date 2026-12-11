"""Authentication and profile routes."""

import re
from bson import ObjectId
from flask import Blueprint, jsonify, request
from flask_bcrypt import Bcrypt
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from pymongo.errors import DuplicateKeyError
from database.connection import get_db
from models.user_model import build_user_document, serialize_user

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")
bcrypt = Bcrypt()


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    full_name = str(data.get("full_name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    student_id = str(data.get("student_id", "")).strip().upper()
    interests = data.get("interests", [])
    preferred_categories = data.get("preferred_categories", [])

    if not full_name or not email or not password:
        return jsonify({"error": "full_name, email, and password are required."}), 400
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return jsonify({"error": "Please enter a valid email address."}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters long."}), 400

    db = get_db()
    if not student_id:
        count = db.users.count_documents({"role": "student"}) + 1
        student_id = f"STU-2026-{count:03d}"

    pw_hash = bcrypt.generate_password_hash(password).decode("utf-8")
    # Never allow self-registration as admin
    doc = build_user_document(
        student_id=student_id,
        full_name=full_name,
        email=email,
        password_hash=pw_hash,
        role="student",
        interests=interests if isinstance(interests, list) else [],
        preferred_categories=preferred_categories if isinstance(preferred_categories, list) else [],
    )

    try:
        res = db.users.insert_one(doc)
    except DuplicateKeyError:
        return jsonify({"error": "An account with this email or student ID already exists."}), 409

    user = serialize_user(db.users.find_one({"_id": res.inserted_id}))
    token = create_access_token(
        identity=user["id"],
        additional_claims={"role": user["role"], "student_id": user["student_id"]},
    )
    return jsonify({"message": "Registration successful.", "access_token": token, "user": user}), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    db = get_db()
    doc = db.users.find_one({"email": email})
    if not doc or not bcrypt.check_password_hash(doc["password_hash"], password):
        return jsonify({"error": "Invalid email or password."}), 401

    user = serialize_user(doc)
    token = create_access_token(
        identity=user["id"],
        additional_claims={"role": user["role"], "student_id": user["student_id"]},
    )
    return jsonify({"message": "Login successful.", "access_token": token, "user": user}), 200


@auth_bp.get("/me")
@jwt_required()
def me():
    user_id = get_jwt_identity()
    if not ObjectId.is_valid(user_id):
        return jsonify({"error": "Invalid token identity."}), 401
    db = get_db()
    doc = db.users.find_one({"_id": ObjectId(user_id)})
    if not doc:
        return jsonify({"error": "User not found."}), 404
    return jsonify({"user": serialize_user(doc)}), 200


@auth_bp.put("/profile")
@jwt_required()
def update_profile():
    user_id = get_jwt_identity()
    if not ObjectId.is_valid(user_id):
        return jsonify({"error": "Invalid token identity."}), 401

    data = request.get_json(silent=True) or {}
    updates = {}
    if "full_name" in data and str(data["full_name"]).strip():
        updates["full_name"] = str(data["full_name"]).strip()
    if "interests" in data and isinstance(data["interests"], list):
        updates["interests"] = [str(i).strip() for i in data["interests"] if str(i).strip()]
    if "preferred_categories" in data and isinstance(data["preferred_categories"], list):
        updates["preferred_categories"] = [
            str(c).strip() for c in data["preferred_categories"] if str(c).strip()
        ]

    if not updates:
        return jsonify({"error": "No valid profile fields provided."}), 400

    db = get_db()
    db.users.update_one({"_id": ObjectId(user_id)}, {"$set": updates})
    doc = db.users.find_one({"_id": ObjectId(user_id)})
    return jsonify({"message": "Profile updated.", "user": serialize_user(doc)}), 200
