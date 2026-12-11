"""Agent Planner: converts detected intent & entities into an ordered tool execution plan."""

from typing import Any, Dict, List


def create_execution_plan(understanding: Dict[str, Any], user_role: str = "student") -> List[Dict[str, Any]]:
    """
    Create an explicit ordered list of tool steps to satisfy the student's request.
    Each step contains: tool, description, and args_template.
    """
    intent = understanding.get("intent", "general_help")
    entities = understanding.get("entities", {}) or {}
    title = entities.get("book_title", "")
    category = entities.get("category", "")
    keywords = entities.get("keywords", [])
    query = title or (" ".join(keywords) if keywords else category)

    if intent == "search_and_availability":
        return [
            {
                "tool": "search_books",
                "description": "Search catalog for matching books",
                "args": {"query": query, "category": category},
            },
            {
                "tool": "check_book_availability",
                "description": "Verify exact copy availability for top matching book",
                "args": {"title": title or query},
            },
        ]

    if intent == "availability_check":
        return [
            {
                "tool": "check_book_availability",
                "description": "Check total, available, and borrowed copies",
                "args": {"title": title or query},
            }
        ]

    if intent == "recommendations":
        topic = " ".join(keywords) if keywords else category
        return [
            {
                "tool": "get_student_profile",
                "description": "Retrieve student profile, interests, and preferred categories",
                "args": {},
            },
            {
                "tool": "get_borrowing_history",
                "description": "Retrieve student borrowing history to analyze past topics",
                "args": {},
            },
            {
                "tool": "recommend_books",
                "description": "Generate personalized book recommendations from MongoDB",
                "args": {"topic": topic},
            },
        ]

    if intent == "borrowing_history":
        return [
            {
                "tool": "get_borrowing_history",
                "description": "Retrieve authenticated student's borrowing records",
                "args": {},
            }
        ]

    if intent == "student_profile":
        return [
            {
                "tool": "get_student_profile",
                "description": "Retrieve authenticated student's profile",
                "args": {},
            }
        ]

    if intent == "popular_books":
        return [
            {
                "tool": "get_popular_books",
                "description": "Retrieve most frequently borrowed books",
                "args": {"limit": 6},
            }
        ]

    if intent == "unavailable_books":
        return [
            {
                "tool": "search_books",
                "description": "Query MongoDB for books with 0 available copies",
                "args": {"only_unavailable": True, "limit": 12},
            }
        ]

    if intent == "category_search":
        if category:
            return [
                {
                    "tool": "search_by_category",
                    "description": f"Search books in category '{category}'",
                    "args": {"category": category},
                }
            ]
        return [
            {
                "tool": "search_books",
                "description": "Search catalog across categories",
                "args": {"query": query},
            }
        ]

    if intent == "borrow_book":
        return [
            {
                "tool": "check_book_availability",
                "description": "Confirm book availability before borrowing",
                "args": {"title": title or query},
            },
            {
                "tool": "borrow_book",
                "description": "Atomically borrow book and create borrowing record",
                "args": {"title": title or query},
            },
        ]

    if intent == "return_book":
        return [
            {
                "tool": "return_book",
                "description": "Verify active borrowing and return book atomically",
                "args": {"title": title or query},
            }
        ]

    if intent == "overdue_books":
        return [
            {
                "tool": "get_overdue_books",
                "description": "Retrieve overdue borrowing records (Admin only)",
                "args": {"user_role": user_role},
            }
        ]

    if intent == "book_search":
        return [
            {
                "tool": "search_books",
                "description": "Search MongoDB catalog by title, author, category, or keywords",
                "args": {"query": query, "category": category},
            }
        ]

    # general_help: no DB tool required unless we show popular books
    return []
