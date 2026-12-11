"""Borrowing and returning routes."""

from bson import ObjectId
from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required
from database.connection import get_db
from models.book_model import serialize_book
from models.borrowing_model import serialize_borrowing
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


@borrowing_bp.get("/read/<borrowing_id>")
@jwt_required()
def read_borrowed_book(borrowing_id):
    """Return full book details and readable study chapters for an active borrowed book."""
    if not ObjectId.is_valid(borrowing_id):
        return jsonify({"error": "Invalid borrowing record ID."}), 400

    user_id = get_jwt_identity()
    is_admin = get_jwt().get("role") == "admin"
    db = get_db()
    rec = db.borrowing_records.find_one({"_id": ObjectId(borrowing_id)})
    if not rec:
        return jsonify({"error": "Borrowing record not found."}), 404

    if not is_admin and str(rec["user_id"]) != str(user_id):
        return jsonify({"error": "You can only read books from your own borrowing records."}), 403

    if rec.get("return_date") is not None or rec.get("status") == "returned":
        return jsonify({"error": "This book has already been returned. Borrow it again to read."}), 400

    book_doc = db.books.find_one({"_id": rec["book_id"]})
    if not book_doc:
        return jsonify({"error": "Book not found in catalog."}), 404

    book = serialize_book(book_doc)
    chapters = [
        {
            "number": 1,
            "title": f"Introduction to {book['title']}",
            "content": (
                f"{book['description']} Written by {book['author']} and published by "
                f"{book['publisher']} ({book['publication_year']}), this volume in "
                f"{book['category']} builds a strong conceptual and practical foundation."
            ),
        },
        {
            "number": 2,
            "title": f"Core Concepts in {book['category']}",
            "content": (
                f"In this section, you explore the primary principles, mental models, and "
                f"hands-on workflows that define {book['category']}. Focus on understanding "
                f"how each concept applies to real-world academic and engineering problems."
            ),
        },
        {
            "number": 3,
            "title": "Applied Examples & Best Practices",
            "content": (
                f"Apply what you learned from {book['title']} by working through structured "
                f"exercises, reviewing common pitfalls, and practicing industry-standard patterns "
                f"used by practitioners in {book['category']}."
            ),
        },
        {
            "number": 4,
            "title": "Summary & Review Checklist",
            "content": (
                f"Review key takeaways from {book['title']} (ISBN: {book['isbn']}). "
                f"Need related material? Ask the Smart Library AI Agent for personalized "
                f"next-step recommendations in {book['category']}."
            ),
        },
    ]

    return jsonify(
        {
            "borrowing": serialize_borrowing(rec),
            "book": book,
            "chapters": chapters,
        }
    ), 200
