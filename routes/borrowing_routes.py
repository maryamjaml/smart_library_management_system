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
        msg = str(exc)
        if "Authenticated student account not found" in msg:
            return jsonify({"error": "Session expired or database was reset. Please sign in again."}), 401
        return jsonify({"error": msg}), 400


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
    chapters = book_doc.get("chapters")
    if not chapters:
        from database.seed import _build_full_chapters
        chapters = _build_full_chapters(
            book["title"], book["author"], book["category"], book["description"]
        )

    return jsonify(
        {
            "borrowing": {**serialize_borrowing(rec), "current_chapter": int(rec.get("current_chapter", 1))},
            "book": book,
            "chapters": chapters,
        }
    ), 200


@borrowing_bp.post("/progress/<borrowing_id>")
@jwt_required()
def save_reading_progress(borrowing_id):
    """Save the student's current reading chapter bookmark in MongoDB."""
    if not ObjectId.is_valid(borrowing_id):
        return jsonify({"error": "Invalid borrowing record ID."}), 400
    user_id = get_jwt_identity()
    data = request.get_json(silent=True) or {}
    chapter = max(1, int(data.get("current_chapter", 1)))
    db = get_db()
    rec = db.borrowing_records.find_one({"_id": ObjectId(borrowing_id)})
    if not rec:
        return jsonify({"error": "Borrowing record not found."}), 404
    if str(rec["user_id"]) != str(user_id):
        return jsonify({"error": "Access denied."}), 403
    db.borrowing_records.update_one(
        {"_id": ObjectId(borrowing_id)}, {"$set": {"current_chapter": chapter}}
    )
    return jsonify({"message": "Reading progress saved.", "current_chapter": chapter}), 200
