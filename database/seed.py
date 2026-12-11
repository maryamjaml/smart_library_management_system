"""Database initialization and realistic academic seed script."""

import argparse
from datetime import datetime, timedelta, timezone
from flask_bcrypt import Bcrypt
from database.connection import get_db
from models.book_model import build_book_document
from models.user_model import build_user_document

bcrypt = Bcrypt()

CATEGORIES = [
    {"name": "Python Programming", "description": "Python fundamentals, OOP, async programming, and automation.", "color": "#8b5cf6"},
    {"name": "Artificial Intelligence", "description": "Machine learning, deep learning, NLP, and agentic AI systems.", "color": "#a855f7"},
    {"name": "Web Development", "description": "Frontend, backend, JavaScript, REST APIs, and modern web architecture.", "color": "#6366f1"},
    {"name": "Data Science", "description": "Statistics, data analysis, visualization, and big data engineering.", "color": "#06b6d4"},
    {"name": "Algorithms & Systems", "description": "Data structures, algorithms, operating systems, and distributed computing.", "color": "#10b981"},
    {"name": "Databases", "description": "SQL, NoSQL, MongoDB, indexing, and data modeling.", "color": "#f59e0b"},
    {"name": "Cybersecurity", "description": "Network security, cryptography, ethical hacking, and secure coding.", "color": "#ef4444"},
    {"name": "Software Engineering", "description": "Clean code, design patterns, testing, and system architecture.", "color": "#ec4899"},
]


def _cover_svg(title: str, bg1: str, bg2: str) -> str:
    """Return a clean local cover URL or data URI fallback; we use a themed SVG endpoint."""
    # We'll use a deterministic SVG cover generator route /api/books/cover/<slug> or static SVG
    # For stored cover_image_url, we store clean local static or API-free SVG data URIs?
    # Even cleaner: static/images/default-book.svg or dynamic SVG route /cover?title=...
    from urllib.parse import quote
    return f"/api/books/cover?title={quote(title)}&c1={quote(bg1)}&c2={quote(bg2)}"


SEED_BOOKS = [
    # Python Programming (6)
    ("Python Crash Course", "Eric Matthes", "978-1593279288", "Python Programming", "A hands-on, project-based introduction to programming in Python for beginners.", "No Starch Press", 2023, 6, 4, 34, "#7c3aed", "#3b82f6"),
    ("Fluent Python", "Luciano Ramalho", "978-1492056355", "Python Programming", "Clear, concise, and effective programming in Python with deep dives into data models and concurrency.", "O'Reilly Media", 2022, 4, 2, 29, "#6d28d9", "#4f46e5"),
    ("Automate the Boring Stuff with Python", "Al Sweigart", "978-1593279929", "Python Programming", "Practical programming for total beginners covering file automation, web scraping, and spreadsheets.", "No Starch Press", 2021, 5, 3, 41, "#8b5cf6", "#06b6d4"),
    ("Effective Python: 90 Specific Ways", "Brett Slatkin", "978-0134853987", "Python Programming", "Actionable guidelines and best practices for writing Pythonic, maintainable production code.", "Addison-Wesley", 2022, 3, 0, 27, "#5b21b6", "#7c3aed"),
    ("Python for Data Analysis", "Wes McKinney", "978-1098104030", "Python Programming", "Data wrangling with pandas, NumPy, and Jupyter for scientific and analytical computing.", "O'Reilly Media", 2023, 5, 4, 24, "#4c1d95", "#2563eb"),
    ("Architecture Patterns with Python", "Harry Percival", "978-1492052203", "Python Programming", "Enabling test-driven development, domain-driven design, and event-driven microservices in Python.", "O'Reilly Media", 2021, 3, 2, 16, "#6366f1", "#8b5cf6"),

    # Artificial Intelligence (6)
    ("Artificial Intelligence: A Modern Approach", "Stuart Russell & Peter Norvig", "978-0134610993", "Artificial Intelligence", "The definitive textbook on intelligent agents, search, planning, reasoning, and machine learning.", "Pearson", 2022, 5, 2, 46, "#9333ea", "#4f46e5"),
    ("Hands-On Machine Learning with Scikit-Learn & PyTorch", "Aurelien Geron", "978-1098125974", "Artificial Intelligence", "Concepts, tools, and techniques to build intelligent systems from regression to transformers.", "O'Reilly Media", 2023, 6, 3, 52, "#7e22ce", "#ec4899"),
    ("Building Agentic AI Systems", "Anjanava Biswas", "978-1835884522", "Artificial Intelligence", "Design and implement autonomous tool-using AI agents, planners, and multi-agent orchestrators.", "Packt Publishing", 2025, 4, 3, 31, "#6d28d9", "#06b6d4"),
    ("Deep Learning", "Ian Goodfellow", "978-0262035613", "Artificial Intelligence", "Comprehensive mathematical and algorithmic foundations of deep neural networks.", "MIT Press", 2020, 3, 0, 38, "#581c87", "#7c3aed"),
    ("Natural Language Processing with Transformers", "Lewis Tunstall", "978-1098136796", "Artificial Intelligence", "Building language applications with Hugging Face, attention models, and large language models.", "O'Reilly Media", 2022, 4, 2, 26, "#a855f7", "#6366f1"),
    ("Reinforcement Learning: An Introduction", "Richard S. Sutton", "978-0262039246", "Artificial Intelligence", "Foundational text on Markov decision processes, Q-learning, and policy gradient methods.", "MIT Press", 2021, 3, 1, 19, "#7c3aed", "#10b981"),

    # Web Development (6)
    ("JavaScript for Beginners", "Mark Myers", "978-1497408184", "Web Development", "A smarter, interactive way to learn JavaScript fundamentals, DOM manipulation, and async code.", "CreateSpace", 2022, 5, 3, 35, "#4f46e5", "#06b6d4"),
    ("Eloquent JavaScript", "Marijn Haverbeke", "978-1718504103", "Web Development", "A modern introduction to programming in JavaScript covering functions, async, and Node/browser APIs.", "No Starch Press", 2024, 5, 4, 30, "#6366f1", "#8b5cf6"),
    ("Flask Web Development", "Miguel Grinberg", "978-1491991732", "Web Development", "Developing scalable web applications and RESTful APIs with Python and Flask.", "O'Reilly Media", 2022, 4, 2, 28, "#3b82f6", "#7c3aed"),
    ("HTML and CSS: Design and Build Websites", "Jon Duckett", "978-1118008188", "Web Development", "Visual, beginner-friendly guide to semantic HTML5, responsive CSS3, and modern layout design.", "Wiley", 2021, 6, 5, 22, "#ec4899", "#8b5cf6"),
    ("You Don't Know JS Yet", "Kyle Simpson", "978-1098124045", "Web Development", "Deep dive into JavaScript scope, closures, prototypes, and asynchronous execution.", "O'Reilly Media", 2023, 4, 0, 25, "#4338ca", "#06b6d4"),
    ("Web Security for Developers", "Malcolm McDonald", "978-1593279943", "Web Development", "Real-world defenses against XSS, CSRF, SQL injection, and broken authentication.", "No Starch Press", 2022, 3, 2, 17, "#ef4444", "#7c3aed"),

    # Data Science (5)
    ("Data Science from Scratch", "Joel Grus", "978-1492041139", "Data Science", "First principles with Python: linear algebra, statistics, probability, and machine learning.", "O'Reilly Media", 2021, 4, 3, 23, "#0891b2", "#6366f1"),
    ("Storytelling with Data", "Cole Nussbaumer Knaflic", "978-1119002253", "Data Science", "A data visualization guide for business professionals and researchers.", "Wiley", 2020, 4, 3, 20, "#06b6d4", "#8b5cf6"),
    ("Practical Statistics for Data Scientists", "Peter Bruce", "978-1492072942", "Data Science", "50+ essential statistical concepts using R and Python for exploratory data analysis.", "O'Reilly Media", 2022, 5, 4, 21, "#0284c7", "#4f46e5"),
    ("Designing Data-Intensive Applications", "Martin Kleppmann", "978-1449373320", "Data Science", "The big ideas behind reliable, scalable, and maintainable distributed data systems.", "O'Reilly Media", 2023, 5, 1, 48, "#2563eb", "#7c3aed"),
    ("Introduction to Statistical Learning", "Gareth James", "978-1071614174", "Data Science", "Accessible overview of statistical learning methods with Python applications.", "Springer", 2023, 4, 4, 18, "#0d9488", "#6366f1"),

    # Algorithms & Systems (5)
    ("Grokking Algorithms", "Aditya Bhargava", "978-1617292231", "Algorithms & Systems", "An illustrated, beginner-friendly guide for programmers and curious learners.", "Manning", 2024, 6, 4, 39, "#10b981", "#3b82f6"),
    ("Introduction to Algorithms (CLRS)", "Thomas H. Cormen", "978-0262046305", "Algorithms & Systems", "Comprehensive reference on data structures, graph algorithms, dynamic programming, and NP-completeness.", "MIT Press", 2022, 5, 2, 44, "#059669", "#6366f1"),
    ("Operating System Concepts", "Abraham Silberschatz", "978-1119800361", "Algorithms & Systems", "Processes, threads, concurrency, memory management, and file systems.", "Wiley", 2021, 4, 3, 19, "#047857", "#06b6d4"),
    ("Computer Networking: A Top-Down Approach", "James Kurose", "978-0136681557", "Algorithms & Systems", "Protocols, HTTP, TCP/IP, routing, and wireless networks explained top-down.", "Pearson", 2022, 4, 3, 15, "#0d9488", "#4f46e5"),
    ("Cracking the Coding Interview", "Gayle Laakmann McDowell", "978-0984782857", "Algorithms & Systems", "189 programming questions and solutions on algorithms, trees, graphs, and system design.", "CareerCup", 2021, 5, 1, 43, "#10b981", "#8b5cf6"),

    # Databases (5)
    ("MongoDB: The Definitive Guide", "Shannon Bradshaw", "978-1491954461", "Databases", "Powerful and scalable data storage with MongoDB schema design, aggregation, and indexing.", "O'Reilly Media", 2022, 5, 3, 33, "#16a34a", "#059669"),
    ("Database Internals", "Alex Petrov", "978-1492040347", "Databases", "A deep dive into how distributed data systems and storage engines work.", "O'Reilly Media", 2021, 3, 2, 16, "#d97706", "#7c3aed"),
    ("SQL Queries for Mere Mortals", "John L. Viescas", "978-0134858333", "Databases", "Hands-on guide to writing accurate, performant relational database queries.", "Addison-Wesley", 2020, 4, 4, 14, "#f59e0b", "#ef4444"),
    ("Seven Databases in Seven Weeks", "Luc Perkins", "978-1680502534", "Databases", "Explore PostgreSQL, MongoDB, Redis, Neo4j, and modern database paradigms.", "Pragmatic Bookshelf", 2021, 3, 2, 12, "#ea580c", "#6366f1"),
    ("High Performance MySQL", "Silvia Botros", "978-1492080510", "Databases", "Optimization, backups, replication, and scaling for production relational databases.", "O'Reilly Media", 2022, 3, 0, 15, "#b45309", "#8b5cf6"),

    # Cybersecurity (4)
    ("The Web Application Hacker's Handbook", "Dafydd Stuttard", "978-1118026472", "Cybersecurity", "Finding and exploiting security flaws in modern web applications.", "Wiley", 2020, 4, 2, 24, "#dc2626", "#7c3aed"),
    ("Serious Cryptography", "Jean-Philippe Aumasson", "978-1593278267", "Cybersecurity", "A practical introduction to modern encryption, hashing, and TLS.", "No Starch Press", 2021, 3, 2, 18, "#b91c1c", "#4f46e5"),
    ("Linux Basics for Hackers", "OccupyTheWeb", "978-1593278557", "Cybersecurity", "Getting started with networking, scripting, and security in Kali Linux.", "No Starch Press", 2022, 5, 4, 27, "#ef4444", "#06b6d4"),
    ("Practical Malware Analysis", "Michael Sikorski", "978-1593272906", "Cybersecurity", "The hands-on guide to dissecting malicious software safely.", "No Starch Press", 2020, 3, 2, 14, "#991b1b", "#6366f1"),

    # Software Engineering (5)
    ("Clean Code", "Robert C. Martin", "978-0132350884", "Software Engineering", "A handbook of agile software craftsmanship, naming, functions, and refactoring.", "Prentice Hall", 2020, 6, 3, 47, "#db2777", "#7c3aed"),
    ("The Pragmatic Programmer", "David Thomas & Andrew Hunt", "978-0135957059", "Software Engineering", "Your journey to mastery in software engineering, modularity, and pragmatic design.", "Addison-Wesley", 2022, 5, 4, 36, "#be185d", "#4f46e5"),
    ("Design Patterns", "Erich Gamma", "978-0201633610", "Software Engineering", "Elements of reusable object-oriented software architecture.", "Addison-Wesley", 2020, 4, 3, 28, "#9d174d", "#6366f1"),
    ("System Design Interview", "Alex Xu", "978-1736049112", "Software Engineering", "An insider's guide to designing scalable distributed systems.", "ByteByteGo", 2023, 5, 2, 42, "#ec4899", "#06b6d4"),
    ("Head First Design Patterns", "Eric Freeman", "978-1492078005", "Software Engineering", "Brain-friendly guide to building extensible and maintainable object-oriented software.", "O'Reilly Media", 2021, 4, 3, 25, "#f43f5e", "#8b5cf6"),
]

SEED_USERS = [
    ("ADM-001", "Dr. Elena Vance", "admin@smartlibrary.edu", "Admin@123", "admin", ["AI Governance", "Library Systems"], ["Artificial Intelligence", "Software Engineering"]),
    ("STU-2026-001", "Alex Morgan", "alex.morgan@university.edu", "Student@123", "student", ["Python", "Agentic AI", "Web Development"], ["Python Programming", "Artificial Intelligence", "Web Development"]),
    ("STU-2026-002", "Priya Sharma", "priya.sharma@university.edu", "Student@123", "student", ["Machine Learning", "NLP", "Data Science"], ["Artificial Intelligence", "Data Science"]),
    ("STU-2026-003", "Liam Chen", "liam.chen@university.edu", "Student@123", "student", ["JavaScript", "REST APIs", "Frontend"], ["Web Development", "Software Engineering"]),
    ("STU-2026-004", "Sofia Martinez", "sofia.martinez@university.edu", "Student@123", "student", ["Algorithms", "Competitive Coding"], ["Algorithms & Systems", "Python Programming"]),
    ("STU-2026-005", "Noah Williams", "noah.williams@university.edu", "Student@123", "student", ["MongoDB", "Distributed Systems"], ["Databases", "Data Science"]),
    ("STU-2026-006", "Aisha Patel", "aisha.patel@university.edu", "Student@123", "student", ["Network Security", "Cryptography"], ["Cybersecurity", "Algorithms & Systems"]),
    ("STU-2026-007", "Ethan Brooks", "ethan.brooks@university.edu", "Student@123", "student", ["Clean Architecture", "System Design"], ["Software Engineering", "Databases"]),
    ("STU-2026-008", "Maya Lin", "maya.lin@university.edu", "Student@123", "student", ["Deep Learning", "Computer Vision"], ["Artificial Intelligence", "Python Programming"]),
    ("STU-2026-009", "Lucas Rossi", "lucas.rossi@university.edu", "Student@123", "student", ["HTML", "CSS", "Beginner Coding"], ["Web Development", "Python Programming"]),
    ("STU-2026-010", "Zara Khan", "zara.khan@university.edu", "Student@123", "student", ["Statistics", "Data Visualization"], ["Data Science", "Python Programming"]),
]


def seed_database(reset: bool = False) -> dict:
    """Seed MongoDB with categories, books, users, borrowing records, and initial agent logs."""
    db = get_db()

    if reset:
        for col in [
            "users",
            "books",
            "categories",
            "borrowing_records",
            "agent_conversations",
            "agent_activities",
        ]:
            db[col].delete_many({})

    if db.books.count_documents({}) > 0 and db.users.count_documents({}) > 0 and not reset:
        return {
            "seeded": False,
            "message": "Database already contains seed data.",
            "books": db.books.count_documents({}),
            "users": db.users.count_documents({}),
        }

    now = datetime.now(timezone.utc)

    # 1. Categories
    for cat in CATEGORIES:
        db.categories.update_one(
            {"name": cat["name"]},
            {"$set": {**cat, "created_date": now}},
            upsert=True,
        )

    # 2. Books
    book_docs = []
    for idx, b in enumerate(SEED_BOOKS):
        (
            title,
            author,
            isbn,
            category,
            desc,
            publisher,
            year,
            total,
            avail,
            borrow_cnt,
            c1,
            c2,
        ) = b
        doc = build_book_document(
            {
                "title": title,
                "author": author,
                "isbn": isbn,
                "category": category,
                "description": desc,
                "publisher": publisher,
                "publication_year": year,
                "cover_image_url": _cover_svg(title, c1, c2),
                "total_copies": total,
                "available_copies": avail,
                "borrow_count": borrow_cnt,
                "created_date": now - timedelta(days=(len(SEED_BOOKS) - idx)),
            }
        )
        book_docs.append(doc)

    if book_docs:
        db.books.insert_many(book_docs)

    all_books = {b["title"]: b for b in db.books.find({})}

    # 3. Users
    user_docs = []
    for sid, name, email, pw, role, interests, prefs in SEED_USERS:
        pw_hash = bcrypt.generate_password_hash(pw).decode("utf-8")
        user_docs.append(
            build_user_document(
                student_id=sid,
                full_name=name,
                email=email,
                password_hash=pw_hash,
                role=role,
                interests=interests,
                preferred_categories=prefs,
            )
        )
    if user_docs:
        db.users.insert_many(user_docs)

    all_users = {u["email"]: u for u in db.users.find({})}

    # 4. Borrowing Records (realistic mix of active, returned, and overdue across past 60 days)
    sample_borrows = [
        # Alex Morgan (primary demo student)
        ("alex.morgan@university.edu", "Python Crash Course", 25, 11, 12, "returned"),
        ("alex.morgan@university.edu", "JavaScript for Beginners", 18, 4, 6, "returned"),
        ("alex.morgan@university.edu", "Building Agentic AI Systems", 5, -9, None, "active"),
        ("alex.morgan@university.edu", "Clean Code", 2, -12, None, "active"),
        # Priya Sharma
        ("priya.sharma@university.edu", "Hands-On Machine Learning with Scikit-Learn & PyTorch", 20, 6, None, "active"),  # overdue!
        ("priya.sharma@university.edu", "Data Science from Scratch", 35, 21, 23, "returned"),
        # Liam Chen
        ("liam.chen@university.edu", "Flask Web Development", 4, -10, None, "active"),
        ("liam.chen@university.edu", "You Don't Know JS Yet", 19, 5, None, "active"),  # overdue!
        # Sofia Martinez
        ("sofia.martinez@university.edu", "Grokking Algorithms", 10, -4, None, "active"),
        ("sofia.martinez@university.edu", "Introduction to Algorithms (CLRS)", 40, 26, 28, "returned"),
        # Noah Williams
        ("noah.williams@university.edu", "MongoDB: The Definitive Guide", 6, -8, None, "active"),
        ("noah.williams@university.edu", "Designing Data-Intensive Applications", 22, 8, None, "active"),  # overdue!
        # Aisha Patel
        ("aisha.patel@university.edu", "The Web Application Hacker's Handbook", 3, -11, None, "active"),
        # Ethan Brooks
        ("ethan.brooks@university.edu", "System Design Interview", 12, -2, None, "active"),
        ("ethan.brooks@university.edu", "The Pragmatic Programmer", 30, 16, 17, "returned"),
        # Maya Lin
        ("maya.lin@university.edu", "Deep Learning", 16, 2, None, "active"),  # overdue!
        # Zara Khan
        ("zara.khan@university.edu", "Practical Statistics for Data Scientists", 1, -13, None, "active"),
        ("zara.khan@university.edu", "Automate the Boring Stuff with Python", 28, 14, 15, "returned"),
    ]

    borrowing_docs = []
    for email, title, borrowed_days_ago, due_days_ago, returned_days_ago, status in sample_borrows:
        user = all_users.get(email)
        book = all_books.get(title)
        if not user or not book:
            continue
        borrow_dt = now - timedelta(days=borrowed_days_ago)
        due_dt = now - timedelta(days=due_days_ago)
        return_dt = (now - timedelta(days=returned_days_ago)) if returned_days_ago is not None else None

        borrowing_docs.append(
            {
                "user_id": user["_id"],
                "student_id": user["student_id"],
                "student_name": user["full_name"],
                "book_id": book["_id"],
                "book_title": book["title"],
                "book_author": book["author"],
                "book_category": book["category"],
                "borrow_date": borrow_dt,
                "due_date": due_dt,
                "return_date": return_dt,
                "status": status,
            }
        )

    if borrowing_docs:
        db.borrowing_records.insert_many(borrowing_docs)

    return {
        "seeded": True,
        "categories": db.categories.count_documents({}),
        "books": db.books.count_documents({}),
        "users": db.users.count_documents({}),
        "borrowing_records": db.borrowing_records.count_documents({}),
    }


def main():
    parser = argparse.ArgumentParser(description="Initialize and seed Smart Library AI Agent MongoDB.")
    parser.add_argument("--reset", action="store_true", help="Drop existing collections before seeding.")
    args = parser.parse_args()
    result = seed_database(reset=args.reset)
    print(f"Seed result: {result}")


if __name__ == "__main__":
    main()
