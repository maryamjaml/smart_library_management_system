"""Real-time MongoDB analytics service for Dashboard and Admin Panel."""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict
from pymongo import DESCENDING
from database.connection import get_db
from models.book_model import serialize_book
from models.borrowing_model import serialize_borrowing


def get_dashboard_analytics() -> Dict[str, Any]:
    """Compute all dashboard statistics, charts, and recent activity directly from MongoDB."""
    db = get_db()
    now = datetime.now(timezone.utc)

    # Book copy totals
    copy_agg = list(
        db.books.aggregate(
            [
                {
                    "$group": {
                        "_id": None,
                        "total_titles": {"$sum": 1},
                        "total_copies": {"$sum": "$total_copies"},
                        "available_copies": {"$sum": "$available_copies"},
                    }
                }
            ]
        )
    )
    if copy_agg:
        total_titles = int(copy_agg[0]["total_titles"])
        total_copies = int(copy_agg[0]["total_copies"])
        available_copies = int(copy_agg[0]["available_copies"])
    else:
        total_titles = total_copies = available_copies = 0

    borrowed_copies = max(0, total_copies - available_copies)
    registered_students = db.users.count_documents({"role": "student"})
    active_borrowings = db.borrowing_records.count_documents({"return_date": None})
    overdue_books = db.borrowing_records.count_documents(
        {"return_date": None, "due_date": {"$lt": now}}
    )
    total_ai_queries = db.agent_activities.count_documents({})

    # Weekly borrowing activity (last 7 days)
    weekly_labels = []
    weekly_borrows = []
    weekly_returns = []
    for offset in range(6, -1, -1):
        day_start = (now - timedelta(days=offset)).replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        weekly_labels.append(day_start.strftime("%a"))
        b_cnt = db.borrowing_records.count_documents(
            {"borrow_date": {"$gte": day_start, "$lt": day_end}}
        )
        r_cnt = db.borrowing_records.count_documents(
            {"return_date": {"$gte": day_start, "$lt": day_end}}
        )
        weekly_borrows.append(b_cnt)
        weekly_returns.append(r_cnt)

    # Monthly borrowing trends (last 6 months)
    monthly_labels = []
    monthly_counts = []
    for m_offset in range(5, -1, -1):
        # Compute approximate month start cleanly
        year = now.year
        month = now.month - m_offset
        while month <= 0:
            month += 12
            year -= 1
        m_start = datetime(year, month, 1, tzinfo=timezone.utc)
        next_month = month + 1
        next_year = year
        if next_month > 12:
            next_month = 1
            next_year += 1
        m_end = datetime(next_year, next_month, 1, tzinfo=timezone.utc)
        monthly_labels.append(m_start.strftime("%b %Y"))
        cnt = db.borrowing_records.count_documents(
            {"borrow_date": {"$gte": m_start, "$lt": m_end}}
        )
        monthly_counts.append(cnt)

    # Most popular books (top 6)
    popular_docs = list(db.books.find({}).sort("borrow_count", DESCENDING).limit(6))
    popular_books = [serialize_book(b) for b in popular_docs]

    # Category distribution
    cat_agg = list(
        db.books.aggregate(
            [
                {"$group": {"_id": "$category", "count": {"$sum": 1}}},
                {"$sort": {"count": -1}},
            ]
        )
    )
    category_distribution = [
        {"category": item["_id"], "count": item["count"]} for item in cat_agg
    ]

    # Recently added books
    recent_book_docs = list(db.books.find({}).sort("created_date", DESCENDING).limit(5))
    recently_added_books = [serialize_book(b) for b in recent_book_docs]

    # Recent borrowing transactions
    recent_borrow_docs = list(
        db.borrowing_records.find({}).sort("borrow_date", DESCENDING).limit(6)
    )
    recent_borrowings = [serialize_borrowing(r) for r in recent_borrow_docs]

    # Recent AI agent activities
    recent_agent_docs = list(
        db.agent_activities.find({}).sort("created_at", DESCENDING).limit(6)
    )
    recent_activities = []
    for act in recent_agent_docs:
        created_at = act.get("created_at")
        recent_activities.append(
            {
                "id": str(act["_id"]),
                "user_name": act.get("user_name", "Student"),
                "query": act.get("query", ""),
                "intent": act.get("intent", ""),
                "status": act.get("status", "completed"),
                "tools_used": act.get("tools_used", []),
                "duration_ms": act.get("duration_ms", 0),
                "provider": act.get("provider", "rule_based"),
                "created_at": created_at.isoformat() if isinstance(created_at, datetime) else created_at,
            }
        )

    return {
        "stats": {
            "total_books": total_titles,
            "total_copies": total_copies,
            "available_books": available_copies,
            "borrowed_books": borrowed_copies,
            "registered_students": registered_students,
            "active_borrowings": active_borrowings,
            "overdue_books": overdue_books,
            "total_ai_queries": total_ai_queries,
        },
        "charts": {
            "weekly_activity": {
                "labels": weekly_labels,
                "borrows": weekly_borrows,
                "returns": weekly_returns,
            },
            "monthly_trends": {
                "labels": monthly_labels,
                "counts": monthly_counts,
            },
            "popular_books": {
                "labels": [b["title"][:24] + ("..." if len(b["title"]) > 24 else "") for b in popular_books],
                "counts": [b["borrow_count"] for b in popular_books],
            },
            "category_distribution": category_distribution,
        },
        "popular_books": popular_books,
        "recently_added_books": recently_added_books,
        "recent_borrowings": recent_borrowings,
        "recent_activities": recent_activities,
    }
