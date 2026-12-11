"""Dashboard and Admin analytics routes."""

from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from routes.decorators import admin_required
from services.analytics_service import get_dashboard_analytics
from services.borrowing_service import get_overdue_borrowings
from services.book_service import list_categories

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.get("/dashboard")
@jwt_required()
def dashboard_data():
    data = get_dashboard_analytics()
    return jsonify(data), 200


@admin_bp.get("/overview")
@admin_required
def admin_overview():
    analytics = get_dashboard_analytics()
    overdue = get_overdue_borrowings()
    categories = list_categories()
    return jsonify(
        {
            "stats": analytics["stats"],
            "overdue_records": overdue,
            "categories": categories,
            "recent_activities": analytics["recent_activities"],
            "recent_borrowings": analytics["recent_borrowings"],
        }
    ), 200
