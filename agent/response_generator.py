"""Response Generator: creates grounded natural language responses strictly from tool outputs."""

import json
import logging
from typing import Any, Dict, List
from config import Config

logger = logging.getLogger(__name__)


def _format_rule_based_response(
    message: str,
    understanding: Dict[str, Any],
    tool_results: List[Dict[str, Any]],
) -> str:
    """Format an accurate, grounded response directly from tool execution results."""
    intent = understanding.get("intent", "general_help")

    if intent == "general_help" or not tool_results:
        return (
            "Hello! I am the **Smart Library AI Agent**. I can help you with:\n"
            "- **Searching books** by title, author, category, or keywords\n"
            "- **Checking real-time availability** (total & available copies)\n"
            "- **Personalized recommendations** based on your profile and borrowing history\n"
            "- **Viewing your borrowing history** and active due dates\n"
            "- **Borrowing or returning books** directly from chat\n\n"
            "Try asking: *\"Find Python programming books\"* or *\"Show my borrowing history\"*."
        )

    # Check if any critical tool failed
    errors = [r["error"] for r in tool_results if not r["success"] and r.get("error")]

    if intent in ("search_and_availability", "availability_check"):
        avail_res = next((r for r in tool_results if r["tool"] == "check_book_availability" and r["success"]), None)
        search_res = next((r for r in tool_results if r["tool"] == "search_books" and r["success"]), None)
        parts = []
        if avail_res:
            d = avail_res["data"]
            status_text = (
                f"**{d['available_copies']} of {d['total_copies']}** copies available"
                if d["is_available"]
                else f"currently **unavailable** (0 of {d['total_copies']} copies available)"
            )
            parts.append(f"**{d['title']}** by *{d['author']}* is {status_text} ({d['availability_status']}).")
        if search_res:
            books = search_res["data"].get("books", [])
            if books:
                parts.append(f"I found **{len(books)}** matching book(s) in the library catalog.")
            elif not avail_res:
                parts.append("I couldn't find any books matching your search in the catalog.")
        if parts:
            return "\n\n".join(parts)
        return errors[0] if errors else "No matching book was found in the library database."

    if intent in ("book_search", "category_search", "unavailable_books", "popular_books"):
        res = tool_results[-1]
        if not res["success"]:
            return f"I encountered an issue searching the catalog: {res['error']}"
        books = res["data"].get("books", [])
        if not books:
            return "No matching books were found in the MongoDB catalog for that query."
        if intent == "unavailable_books":
            return f"There are currently **{len(books)}** book(s) with 0 available copies in the library:"
        if intent == "popular_books":
            return f"Here are the **{len(books)}** most popular books based on borrowing records:"
        return f"I found **{len(books)}** book(s) matching your request in the library catalog:"

    if intent == "recommendations":
        rec_res = next((r for r in tool_results if r["tool"] == "recommend_books" and r["success"]), None)
        if not rec_res:
            return errors[0] if errors else "Could not generate recommendations right now."
        books = rec_res["data"].get("books", [])
        cats = rec_res["data"].get("based_on_categories", [])
        cat_note = f" based on your interest in **{', '.join(cats[:3])}**" if cats else ""
        return f"Here are **{len(books)}** personalized book recommendations{cat_note}:"

    if intent == "borrowing_history":
        res = tool_results[0]
        if not res["success"]:
            return f"Could not retrieve borrowing history: {res['error']}"
        d = res["data"]
        if d["total"] == 0:
            return "You have no borrowing records yet. Ask me to recommend or search for a book to get started!"
        lines = [f"You have **{d['total']}** total borrowing record(s) (**{d['active_count']}** active/overdue, **{d['returned_count']}** returned):"]
        for rec in d["records"][:8]:
            due = rec["due_date"][:10] if rec.get("due_date") else "N/A"
            lines.append(f"- **{rec['book_title']}** — Status: `{rec['status'].upper()}` (Due: {due})")
        return "\n".join(lines)

    if intent == "student_profile":
        res = tool_results[0]
        if not res["success"]:
            return f"Could not retrieve profile: {res['error']}"
        p = res["data"]
        return (
            f"**Student Profile — {p['full_name']}** (`{p['student_id']}`)\n"
            f"- Email: {p['email']}\n"
            f"- Preferred Categories: {', '.join(p.get('preferred_categories', [])) or 'None set'}\n"
            f"- Interests: {', '.join(p.get('interests', [])) or 'None set'}"
        )

    if intent == "borrow_book":
        borrow_res = next((r for r in tool_results if r["tool"] == "borrow_book"), None)
        if borrow_res and borrow_res["success"]:
            d = borrow_res["data"]
            due = d["due_date"][:10] if d.get("due_date") else "14 days"
            return (
                f"Successfully borrowed **{d['book_title']}**!\n"
                f"- Due Date: **{due}**\n"
                f"- Status: `{d['status'].upper()}`"
            )
        return f"Unable to complete borrowing: {errors[0] if errors else 'Book unavailable.'}"

    if intent == "return_book":
        ret_res = next((r for r in tool_results if r["tool"] == "return_book"), None)
        if ret_res and ret_res["success"]:
            d = ret_res["data"]
            return f"Successfully returned **{d['book_title']}**. Thank you!"
        return f"Unable to return book: {errors[0] if errors else 'No matching active borrowing found.'}"

    if intent == "overdue_books":
        res = tool_results[0]
        if not res["success"]:
            return res["error"]
        recs = res["data"].get("records", [])
        if not recs:
            return "Great news! There are currently **0** overdue books in the library."
        lines = [f"Found **{len(recs)}** overdue borrowing record(s):"]
        for r in recs[:10]:
            due = r["due_date"][:10] if r.get("due_date") else "N/A"
            lines.append(f"- **{r['book_title']}** borrowed by {r['student_name']} (`{r['student_id']}`) — Due: {due}")
        return "\n".join(lines)

    return "Request processed."


def generate_final_response(
    message: str,
    understanding: Dict[str, Any],
    tool_results: List[Dict[str, Any]],
) -> str:
    """Use Gemini to summarize real tool outputs if configured, else rule-based formatter."""
    if Config.AI_PROVIDER == "gemini" and Config.GEMINI_API_KEY and tool_results:
        try:
            from google import genai

            client = genai.Client(api_key=Config.GEMINI_API_KEY)
            compact_results = json.dumps(tool_results, default=str)[:6000]
            prompt = f"""You are the Smart Library AI Agent.
Answer the student's question using ONLY the verified MongoDB tool outputs below.
NEVER invent book titles, copy counts, availability, or borrowing records not present in the tool outputs.
Keep the response concise, helpful, and formatted in clean Markdown.

Student Request: {message}
Detected Intent: {understanding.get('intent')}
Verified Tool Outputs:
{compact_results}
"""
            resp = client.models.generate_content(
                model=Config.GEMINI_MODEL,
                contents=prompt,
            )
            text = (resp.text or "").strip()
            if text:
                return text
        except Exception as exc:
            logger.warning("Gemini response generation failed (%s); using rule-based formatter.", exc)

    return _format_rule_based_response(message, understanding, tool_results)
