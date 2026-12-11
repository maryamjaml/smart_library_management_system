"""Book catalog, category, and cover SVG routes."""

import html
from flask import Blueprint, Response, jsonify, request
from flask_jwt_extended import jwt_required
from routes.decorators import admin_required
from services import book_service

book_bp = Blueprint("books", __name__, url_prefix="/api/books")


@book_bp.get("")
@jwt_required()
def get_books():
    q = request.args.get("q", "")
    category = request.args.get("category", "")
    availability = request.args.get("availability", "")
    sort_by = request.args.get("sort", "newest")
    page = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 12))

    result = book_service.list_books(
        query=q,
        category=category,
        availability=availability,
        sort_by=sort_by,
        page=page,
        per_page=per_page,
    )
    return jsonify(result), 200


@book_bp.get("/categories")
@jwt_required()
def get_categories():
    return jsonify({"categories": book_service.list_categories()}), 200


@book_bp.post("/categories")
@admin_required
def add_category():
    data = request.get_json(silent=True) or {}
    try:
        cat = book_service.create_category(
            name=str(data.get("name", "")),
            description=str(data.get("description", "")),
            color=str(data.get("color", "#8b5cf6")),
        )
        return jsonify({"category": cat}), 201
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@book_bp.get("/cover")
def dynamic_cover_svg():
    """Generate a crisp, themed SVG book cover for any title."""
    title = html.escape(request.args.get("title", "Smart Library")[:42])
    c1 = html.escape(request.args.get("c1", "#7c3aed"))
    c2 = html.escape(request.args.get("c2", "#3b82f6"))
    words = title.split()
    line1 = " ".join(words[:3])
    line2 = " ".join(words[3:6])
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="240" height="320" viewBox="0 0 240 320">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{c1}"/>
      <stop offset="100%" stop-color="{c2}"/>
    </linearGradient>
  </defs>
  <rect width="240" height="320" rx="14" fill="#0f172a"/>
  <rect x="8" y="8" width="224" height="304" rx="10" fill="url(#g)" opacity="0.92"/>
  <rect x="18" y="18" width="204" height="284" rx="8" fill="#090d16" fill-opacity="0.35"/>
  <circle cx="120" cy="110" r="34" fill="#ffffff" fill-opacity="0.16"/>
  <text x="120" y="118" text-anchor="middle" fill="#ffffff" font-family="Inter,Arial,sans-serif" font-size="24" font-weight="700">AI</text>
  <text x="120" y="190" text-anchor="middle" fill="#ffffff" font-family="Inter,Arial,sans-serif" font-size="14" font-weight="700">{line1}</text>
  <text x="120" y="212" text-anchor="middle" fill="#e2e8f0" font-family="Inter,Arial,sans-serif" font-size="13" font-weight="500">{line2}</text>
  <text x="120" y="278" text-anchor="middle" fill="#cbd5e1" font-family="Inter,Arial,sans-serif" font-size="10" letter-spacing="2">SMART LIBRARY</text>
</svg>"""
    return Response(svg, mimetype="image/svg+xml")


@book_bp.get("/<book_id>")
@jwt_required()
def get_book(book_id):
    book = book_service.get_book_by_id(book_id)
    if not book:
        return jsonify({"error": "Book not found."}), 404
    return jsonify({"book": book}), 200


@book_bp.post("")
@admin_required
def create_book():
    data = request.get_json(silent=True) or {}
    try:
        book = book_service.create_book(data)
        return jsonify({"message": "Book created successfully.", "book": book}), 201
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@book_bp.put("/<book_id>")
@admin_required
def update_book(book_id):
    data = request.get_json(silent=True) or {}
    try:
        book = book_service.update_book(book_id, data)
        return jsonify({"message": "Book updated successfully.", "book": book}), 200
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@book_bp.delete("/<book_id>")
@admin_required
def delete_book(book_id):
    try:
        book_service.delete_book(book_id)
        return jsonify({"message": "Book deleted successfully."}), 200
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
