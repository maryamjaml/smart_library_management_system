"""Borrowing and returning routes."""

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required
from routes.decorators import admin_required
from services import borrowing_service

borrowing_bp = Blueprint("borrowing", __name__, url_prefix="/api/borrowing")


@borrowing_bp.post("/borrow")
@jwt_required()
def borrow_book():
    user_id = get_jwt_identity()
    data = request.get_json(silent=True) or {}
    book_id = str(data.get("book_id", "")).strip()
    days = data.get("days")

    if not book_id:
        return jsonify({"error": "book_id is required."}), 400

    try:
        record = borrowing_service.borrow_book_atomic(user_id=user_id, book_id=book_id, days=days)
        return jsonify({"message": "Book borrowed successfully.", "record": record}), 201
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@borrowing_bp.post("/return/<borrowing_id>")
@jwt_required()
def return_book(borrowing_id):
    user_id = get_jwt_identity()
    is_admin = get_jwt().get("role") == "admin"
    try:
        record = borrowing_service.return_book_atomic(
            borrowing_id=borrowing_id, requesting_user_id=user_id, is_admin=is_admin
        )
        return jsonify({"message": "Book returned successfully.", "record": record}), 200
    except PermissionError as exc:
        return jsonify({"error": str(exc)}), 403
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@borrowing_bp.get("/my-history")
@jwt_required()
def my_history():
    user_id = get_jwt_identity()
    status_filter = request.args.get("status", "")
    records = borrowing_service.get_user_borrowing_history(
        user_id=user_id, status_filter=status_filter
    )
    return jsonify({"records": records}), 200


@borrowing_bp.get("/all")
@admin_required
def all_borrowings():
    status_filter = request.args.get("status", "")
    records = borrowing_service.list_all_borrowings(status_filter=status_filter)
    return jsonify({"records": records}), 200


@borrowing_bp.get("/overdue")
@admin_required
def overdue_borrowings():
    records = borrowing_service.get_overdue_borrowings()
    return jsonify({"records": records}), 200
