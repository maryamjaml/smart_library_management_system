"""Registry of all 10 independent Agentic AI tools."""

from agent.tools.search_books import search_books, search_by_category, get_popular_books
from agent.tools.availability import check_book_availability
from agent.tools.recommendations import recommend_books
from agent.tools.borrowing_history import get_borrowing_history
from agent.tools.student_profile import get_student_profile
from agent.tools.borrow_book import borrow_book
from agent.tools.return_book import return_book
from agent.tools.overdue_books import get_overdue_books

__all__ = [
    "search_books",
    "check_book_availability",
    "recommend_books",
    "get_borrowing_history",
    "get_student_profile",
    "get_popular_books",
    "borrow_book",
    "return_book",
    "search_by_category",
    "get_overdue_books",
]
