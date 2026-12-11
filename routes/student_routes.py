"""Student management routes."""

import re
from bson import ObjectId
from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required
from pymongo import DESCENDING
from database.connection import get_db
from models.user_model import serialize_user
from routes.decorators import admin_required
from services.borrowing_service import get_user_borrowing_history

student_bp = Blueprint("students", __name__, url_prefix="/api/students")


@student_bp.get("")
@admin_required
def list_students():
    q = request.args.get("q", "").strip()
    db = get_db()
    filters = {"role": "student"}
    if q:
        regex = {"$regex": re.escape(q), "$options": "i"}
        filters["$or"] = [
            {"full_name": regex},
            {"email": regex},
            {"student_id": regex},
            {"interests": regex},
        ]
    docs = list(db.users.find(filters).sort("registration_date", DESCENDING))
    students = []
    for d in docs:
        s = serialize_user(d)
        s["active_borrowings"] = db.borrowing_records.count_documents(
            {"user_id": d["_id"], "return_date": None}
        )
        students.append(s)
    return jsonify({"students": students}), 200


@student_bp.get("/<user_id>")
@jwt_required()
def get_student_detail(user_id):
    caller_id = get_jwt_identity()
    claims = get_jwt()
    if claims.get("role") != "admin" and caller_id != user_id:
        return jsonify({"error": "Access denied."}), 403

    if not ObjectId.is_valid(user_id):
        return jsonify({"error": "Invalid student ID."}), 400

    db = get_db()
    doc = db.users.find_one({"_id": ObjectId(user_id)})
    if not doc:
        return jsonify({"error": "Student not found."}), 404

    student = serialize_user(doc)
    history = get_user_borrowing_history(user_id)
    return jsonify({"student": student, "borrowing_history": history}), 200
