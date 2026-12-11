"""Intent and entity detection with Google Gemini + rule-based fallback."""

import json
import logging
import re
from typing import Any, Dict, List
from config import Config

logger = logging.getLogger(__name__)

KNOWN_CATEGORIES = [
    "English Novels",
    "Urdu Literature",
    "Story Books",
    "History & Islamic",
    "Science & Self-Help",
    "Python Programming",
    "Artificial Intelligence",
    "Web Development",
    "Data Science",
    "Databases",
]

CATEGORY_ALIASES = {
    "english novel": "English Novels",
    "english novels": "English Novels",
    "novel": "English Novels",
    "novels": "English Novels",
    "fiction": "English Novels",
    "urdu": "Urdu Literature",
    "urdu novel": "Urdu Literature",
    "urdu novels": "Urdu Literature",
    "urdu literature": "Urdu Literature",
    "story": "Story Books",
    "stories": "Story Books",
    "story book": "Story Books",
    "story books": "Story Books",
    "history": "History & Islamic",
    "islamic": "History & Islamic",
    "seerat": "History & Islamic",
    "science": "Science & Self-Help",
    "self-help": "Science & Self-Help",
    "self help": "Science & Self-Help",
    "habits": "Science & Self-Help",
    "python": "Python Programming",
    "ai": "Artificial Intelligence",
    "artificial intelligence": "Artificial Intelligence",
    "machine learning": "Artificial Intelligence",
    "deep learning": "Artificial Intelligence",
    "nlp": "Artificial Intelligence",
    "web": "Web Development",
    "web development": "Web Development",
    "javascript": "Web Development",
    "html": "Web Development",
    "css": "Web Development",
    "flask": "Web Development",
    "data science": "Data Science",
    "statistics": "Data Science",
    "algorithms": "Algorithms & Systems",
    "systems": "Algorithms & Systems",
    "networking": "Algorithms & Systems",
    "database": "Databases",
    "databases": "Databases",
    "mongodb": "Databases",
    "sql": "Databases",
    "cybersecurity": "Cybersecurity",
    "security": "Cybersecurity",
    "software engineering": "Software Engineering",
    "system design": "Software Engineering",
    "design patterns": "Software Engineering",
}


def _extract_entities_rule_based(message: str) -> Dict[str, Any]:
    """Extract book title, author, category, and keywords from natural language."""
    msg = message.strip()
    lower = msg.lower()

    # Check quoted title first
    quoted = re.findall(r'["\']([^"\']{2,80})["\']', msg)
    book_title = quoted[0].strip() if quoted else ""

    # Detect category
    detected_category = ""
    for alias, cat_name in CATEGORY_ALIASES.items():
        if re.search(rf"\b{re.escape(alias)}\b", lower):
            detected_category = cat_name
            break

    # Extract potential book title after phrases like "is X available", "borrow X", "return X"
    if not book_title:
        patterns = [
            r"(?:find|search(?: for)?|about)\s+([a-z0-9][a-z0-9\s:&'\-]{2,60}?)(?:\s+(?:and\s+check|books?|available)\b|\?|$)",
            r"(?:is|check(?: availability(?: of| for)?)?|can i borrow|borrow|return)\s+([a-z0-9][a-z0-9\s:&'\-]{2,60}?)(?:\s+available\b|\?|$)",
        ]
        for pat in patterns:
            m = re.search(pat, lower)
            if m:
                candidate = m.group(1).strip()
                # Strip filler words
                candidate = re.sub(r"^(?:the book|book|a|an|some|any|for|me)\s+", "", candidate).strip()
                if candidate and candidate not in ("this book", "that book", "it", "books", "whether it is", "availability"):
                    book_title = candidate
                    break

    # Keywords: remove stop words
    stop_words = {
        "find", "search", "show", "me", "the", "a", "an", "is", "are", "for", "about",
        "books", "book", "in", "library", "please", "can", "i", "my", "have", "which",
        "available", "availability", "check", "whether", "it", "recommend", "suggest",
        "based", "on", "previous", "borrowing", "history", "currently", "unavailable",
        "popular", "borrow", "return", "profile", "what", "who", "overdue", "and", "to",
        "of", "with", "this", "that", "friendly", "beginner",
    }
    words = re.findall(r"[a-zA-Z0-9\+#]+", lower)
    keywords = [w for w in words if w not in stop_words and len(w) >= 2]

    return {
        "book_title": book_title,
        "author": "",
        "category": detected_category,
        "keywords": keywords[:6],
    }


def detect_intent_rule_based(message: str) -> Dict[str, Any]:
    """Deterministic rule-based intent detector and entity extractor."""
    lower = message.lower().strip()
    entities = _extract_entities_rule_based(message)

    # Order matters: check specific intents first
    if any(k in lower for k in ["overdue", "late book", "past due"]):
        intent = "overdue_books"
        operation = "Retrieve overdue borrowing records"
    elif any(k in lower for k in ["return ", "give back", "returning"]):
        intent = "return_book"
        operation = "Return a borrowed book"
    elif re.search(r"\b(borrow|checkout|check out)\b", lower) and not any(
        k in lower for k in ["history", "borrowed", "borrowing"]
    ):
        intent = "borrow_book"
        operation = "Borrow a book"
    elif any(k in lower for k in ["recommend", "suggest", "for me", "what should i read"]):
        intent = "recommendations"
        operation = "Generate personalized book recommendations"
    elif any(k in lower for k in ["borrowing history", "have i borrowed", "my borrowed", "my books", "loan history"]):
        intent = "borrowing_history"
        operation = "Retrieve student borrowing history"
    elif any(k in lower for k in ["my profile", "student profile", "my account", "my interests"]):
        intent = "student_profile"
        operation = "Retrieve student profile"
    elif any(k in lower for k in ["unavailable", "out of stock", "not available", "0 copies"]):
        intent = "unavailable_books"
        operation = "Find currently unavailable books"
    elif any(k in lower for k in ["popular", "most borrowed", "top books", "trending"]):
        intent = "popular_books"
        operation = "Retrieve popular books"
    elif any(k in lower for k in ["available", "availability", "in stock", "copies left"]):
        if any(k in lower for k in ["find", "search", "show", "look"]):
            intent = "search_and_availability"
            operation = "Search books and verify availability"
        else:
            intent = "availability_check"
            operation = "Check book availability"
    elif any(k in lower for k in ["category", "categories", "browse"]):
        intent = "category_search"
        operation = "Search books by category"
    elif any(k in lower for k in ["find", "search", "book", "books", "novel", "novels", "urdu", "story", "stories", "english", "history", "islamic", "science", "python", "javascript", "ai", "web", "database", "algorithm", "security", "data"]):
        intent = "book_search"
        operation = "Search library catalog"
    else:
        intent = "general_help"
        operation = "Assist student with library capabilities"

    return {
        "intent": intent,
        "operation": operation,
        "entities": entities,
        "provider": "rule_based",
    }


def detect_intent_with_gemini(message: str) -> Dict[str, Any]:
    """Use Google Gemini SDK to classify intent and extract structured entities."""
    from google import genai

    client = genai.Client(api_key=Config.GEMINI_API_KEY)
    prompt = f"""You are the NLU Request Understanding module for a university Smart Library AI Agent.
Analyze the student message and return ONLY valid JSON with these exact keys:
{{
  "intent": one of ["book_search", "availability_check", "search_and_availability", "recommendations", "borrowing_history", "student_profile", "popular_books", "borrow_book", "return_book", "category_search", "unavailable_books", "overdue_books", "general_help"],
  "operation": short description of requested operation,
  "entities": {{
    "book_title": string or "",
    "author": string or "",
    "category": one of {KNOWN_CATEGORIES} or "",
    "keywords": array of short keyword strings
  }}
}}

Student message: {json.dumps(message)}
"""
    response = client.models.generate_content(
        model=Config.GEMINI_MODEL,
        contents=prompt,
    )
    raw = (response.text or "").strip()
    # Extract JSON block if wrapped in markdown fences
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not match:
        raise ValueError("Gemini did not return JSON")
    parsed = json.loads(match.group(0))
    parsed["provider"] = "gemini"
    return parsed


def understand_request(message: str) -> Dict[str, Any]:
    """Understand user request using Gemini if configured, else rule-based fallback."""
    if Config.AI_PROVIDER == "gemini" and Config.GEMINI_API_KEY:
        try:
            return detect_intent_with_gemini(message)
        except Exception as exc:
            logger.warning("Gemini intent detection failed (%s); using rule-based fallback.", exc)

    return detect_intent_rule_based(message)
