"""Database initialization and rich multi-genre library seed script."""

import argparse
from datetime import datetime, timedelta, timezone
from urllib.parse import quote
from flask_bcrypt import Bcrypt
from database.connection import get_db
from models.book_model import build_book_document
from models.user_model import build_user_document

bcrypt = Bcrypt()

CATEGORIES = [
    {"name": "English Novels", "description": "Classic and modern English fiction, literature, and drama.", "color": "#ec4899"},
    {"name": "Urdu Literature", "description": "Famous Urdu novels, afsanay, poetry, and classic prose.", "color": "#10b981"},
    {"name": "Story Books", "description": "World famous fables, adventure tales, and youth classics.", "color": "#f59e0b"},
    {"name": "History & Islamic", "description": "World history, civilizations, biographies, and Islamic studies.", "color": "#14b8a6"},
    {"name": "Science & Self-Help", "description": "Popular science, psychology, productivity, and personal growth.", "color": "#06b6d4"},
    {"name": "Python Programming", "description": "Python fundamentals, OOP, async programming, and automation.", "color": "#8b5cf6"},
    {"name": "Artificial Intelligence", "description": "Machine learning, deep learning, NLP, and agentic AI systems.", "color": "#a855f7"},
    {"name": "Web Development", "description": "Frontend, backend, JavaScript, REST APIs, and modern web architecture.", "color": "#6366f1"},
    {"name": "Data Science", "description": "Statistics, data analysis, visualization, and big data engineering.", "color": "#3b82f6"},
    {"name": "Databases", "description": "SQL, NoSQL, MongoDB, indexing, and data modeling.", "color": "#f97316"},
]


def _cover_svg(title: str, bg1: str, bg2: str) -> str:
    return f"/api/books/cover?title={quote(title)}&c1={quote(bg1)}&c2={quote(bg2)}"


def _build_full_chapters(title: str, author: str, category: str, desc: str) -> list[dict]:
    """Generate a rich 6-chapter readable full-book structure for any book."""
    if category == "Urdu Literature":
        return [
            {
                "number": 1,
                "title": "Bab 1: Aaghaz-e-Safar (The Beginning)",
                "content": (
                    f"{title} by {author} opens with an unforgettable portrayal of human emotion, "
                    f"family bonds, and the quiet struggles of everyday life. {desc}\n\n"
                    "The morning light filtered softly through the courtyard veranda as the characters "
                    "faced choices that would echo for years to come. Through vivid dialogue and "
                    "reflective prose, the opening chapter establishes the moral and spiritual questions "
                    "at the heart of the story—asking what it truly means to stay sincere in a rapidly changing world."
                ),
            },
            {
                "number": 2,
                "title": "Bab 2: Waqt aur Haalaat (Time & Circumstances)",
                "content": (
                    f"As the narrative of {title} unfolds, {author} deepens the conflict between "
                    "personal ambition and inner peace. Characters navigate societal expectations, "
                    "unspoken sacrifices, and the weight of promises made in youth.\n\n"
                    "Every conversation carries layers of meaning—reflecting classic Urdu literary "
                    "tradition where patience, dignity, and self-discovery slowly reshape destiny."
                ),
            },
            {
                "number": 3,
                "title": "Bab 3: Imtihan aur Sabr (Trials & Patience)",
                "content": (
                    "A turning point arrives when unexpected hardship tests the resilience of the main "
                    "protagonist. Far from home and stripped of easy answers, they must confront their "
                    "own pride and past mistakes.\n\n"
                    f"In this pivotal middle section of {title}, {author} captures the delicate "
                    "balance between despair and hope, showing how adversity often becomes the doorway to wisdom."
                ),
            },
            {
                "number": 4,
                "title": "Bab 4: Roshni ki Talash (Search for Light)",
                "content": (
                    "Letters, memories, and unexpected encounters guide the characters toward reconciliation. "
                    "Old misunderstandings begin to dissolve as empathy replaces judgment.\n\n"
                    "The prose slows down to let the reader feel every quiet realization—reminding us "
                    "why this work holds a cherished place in Urdu literature."
                ),
            },
            {
                "number": 5,
                "title": "Bab 5: Manzil aur Nateeja (Climax & Resolution)",
                "content": (
                    f"The threads woven throughout {title} come together in a deeply moving climax. "
                    "Courageous decisions are made not out of anger, but out of clarity and compassion.\n\n"
                    "Long-awaited truths are spoken, and each character steps forward into a transformed future."
                ),
            },
            {
                "number": 6,
                "title": "Ikhtitam: Paigham aur Khulasa (Epilogue & Reflection)",
                "content": (
                    f"In the closing pages of {title}, {author} leaves the reader with timeless reflections "
                    "on gratitude, faith, and human connection.\n\n"
                    "Key Takeaways:\n"
                    "• True strength lies in humility and perseverance.\n"
                    "• Self-reflection transforms hardship into lasting growth.\n"
                    "• Meaningful relationships endure beyond distance and time."
                ),
            },
        ]

    if category in ("English Novels", "Story Books"):
        return [
            {
                "number": 1,
                "title": "Chapter 1: Setting the Scene",
                "content": (
                    f"{title} by {author} begins by drawing the reader into a richly imagined world. "
                    f"{desc}\n\n"
                    "From the very first paragraph, the atmosphere is unmistakable—crafted with sharp "
                    "observation, memorable characters, and an undercurrent of anticipation. We meet the "
                    "central figure at a moment of quiet routine just before everything changes."
                ),
            },
            {
                "number": 2,
                "title": "Chapter 2: The Inciting Journey",
                "content": (
                    "An unexpected arrival or discovery disrupts the ordinary rhythm of life. "
                    "Curiosity and necessity compel the protagonist to step beyond familiar boundaries.\n\n"
                    f"{author} introduces key companions and rivals whose contrasting personalities "
                    "spark lively dialogue and reveal hidden motivations."
                ),
            },
            {
                "number": 3,
                "title": "Chapter 3: Rising Tension & Secrets",
                "content": (
                    "As the journey progresses, obstacles multiply. Misunderstandings, social pressures, "
                    "or mysterious clues challenge what the characters thought they knew.\n\n"
                    f"Every page of {title} builds emotional momentum, weaving humor, suspense, and "
                    "keen insight into human nature."
                ),
            },
            {
                "number": 4,
                "title": "Chapter 4: The Turning Point",
                "content": (
                    "At the heart of the story comes a moment of truth. A difficult choice must be made "
                    "with no guarantee of success. Pride gives way to honesty, and courage is tested.\n\n"
                    "The stakes are now unmistakable, and the consequences will define the ending."
                ),
            },
            {
                "number": 5,
                "title": "Chapter 5: Climax & Transformation",
                "content": (
                    f"All narrative threads converge in the dramatic climax of {title}. "
                    "Through wit, empathy, and determination, the central conflict reaches its resolution.\n\n"
                    "The protagonist emerges wiser—changed forever by the trials endured."
                ),
            },
            {
                "number": 6,
                "title": "Chapter 6: Epilogue & Literary Themes",
                "content": (
                    f"In the final chapter, {author} brings closure to every character's arc while "
                    "leaving a lingering resonance.\n\n"
                    "Core Literary Themes:\n"
                    "• Identity, belonging, and moral courage.\n"
                    "• How empathy bridges misunderstanding.\n"
                    "• The enduring power of storytelling across generations."
                ),
            },
        ]

    # Non-fiction: History & Islamic, Science & Self-Help, Programming, AI, Web, Data, Databases
    return [
        {
            "number": 1,
            "title": f"Chapter 1: Foundations of {title}",
            "content": (
                f"{title} by {author} establishes a clear roadmap for mastering {category}. "
                f"{desc}\n\n"
                "This opening chapter explains why these principles matter today, defines essential "
                "terminology, and frames the core questions explored throughout the book."
            ),
        },
        {
            "number": 2,
            "title": "Chapter 2: Core Principles & Mental Models",
            "content": (
                f"Building on the introduction, {author} breaks down the fundamental building blocks "
                f"of {category}. Rather than memorizing isolated facts, readers learn how the pieces "
                "connect as a coherent system.\n\n"
                "Clear analogies and structured examples make complex ideas immediately approachable."
            ),
        },
        {
            "number": 3,
            "title": "Chapter 3: Methods, Techniques & Evidence",
            "content": (
                "Here the book moves from theory into structured methodology. Step-by-step frameworks, "
                "historical case studies, or hands-on implementations demonstrate how experts solve "
                "real problems in practice."
            ),
        },
        {
            "number": 4,
            "title": "Chapter 4: Real-World Case Studies",
            "content": (
                f"Through detailed real-world scenarios, {title} examines both notable successes and "
                "instructive failures. Readers see how small decisions compound into major outcomes "
                "over time."
            ),
        },
        {
            "number": 5,
            "title": "Chapter 5: Advanced Applications & Common Pitfalls",
            "content": (
                "This chapter addresses subtle edge cases, misconceptions, and advanced strategies "
                "for applying what you've learned in academic, professional, or personal contexts."
            ),
        },
        {
            "number": 6,
            "title": "Chapter 6: Synthesis & Actionable Summary",
            "content": (
                f"In the concluding chapter of {title}, {author} synthesizes the book's central "
                "insights into a practical reference checklist.\n\n"
                "Key Takeaways:\n"
                "• Master the fundamentals before optimizing details.\n"
                "• Apply concepts iteratively with real feedback.\n"
                "• Use the Smart Library AI Agent anytime to explore related books."
            ),
        },
    ]


SEED_BOOKS = [
    # English Novels (7)
    ("Pride and Prejudice", "Jane Austen", "978-0141439518", "English Novels", "A timeless classic of wit, manners, and romance following Elizabeth Bennet and Mr. Darcy.", "Penguin Classics", 2020, 6, 4, 54, "#ec4899", "#8b5cf6"),
    ("1984", "George Orwell", "978-0451524935", "English Novels", "A chilling dystopian masterpiece exploring surveillance, truth, and individual freedom.", "Signet Classic", 2021, 5, 3, 61, "#dc2626", "#1e293b"),
    ("To Kill a Mockingbird", "Harper Lee", "978-0061120084", "English Novels", "A deeply moving novel about justice, empathy, and growing up in the American South.", "Harper Perennial", 2020, 5, 4, 49, "#d97706", "#7c3aed"),
    ("The Great Gatsby", "F. Scott Fitzgerald", "978-0743273565", "English Novels", "A glittering portrait of the Jazz Age, ambition, illusion, and the American Dream.", "Scribner", 2021, 4, 2, 42, "#eab308", "#4f46e5"),
    ("The Alchemist", "Paulo Coelho", "978-0062315007", "English Novels", "An inspiring fable about Santiago, a shepherd boy who journeys to discover his personal legend.", "HarperOne", 2022, 7, 5, 68, "#f59e0b", "#ea580c"),
    ("Jane Eyre", "Charlotte Bronte", "978-0141441146", "English Novels", "A powerful story of independence, resilience, and passion at Thornfield Hall.", "Penguin Classics", 2020, 4, 3, 33, "#be185d", "#6366f1"),
    ("The Kite Runner", "Khaled Hosseini", "978-1594631931", "English Novels", "An unforgettable tale of friendship, betrayal, and redemption set in Kabul.", "Riverhead Books", 2021, 4, 0, 57, "#0284c7", "#7c3aed"),

    # Urdu Literature (6)
    ("Peer-e-Kamil (The Perfect Mentor)", "Umera Ahmad", "978-9690019202", "Urdu Literature", "One of the most beloved modern Urdu novels exploring faith, transformation, and spiritual awakening.", "Ferozsons", 2021, 6, 4, 72, "#10b981", "#059669"),
    ("Raja Gidh", "Bano Qudsia", "978-9693500127", "Urdu Literature", "A celebrated philosophical Urdu novel examining human desire, conscience, and morality.", "Sang-e-Meel", 2020, 5, 3, 58, "#0d9488", "#6366f1"),
    ("Aab-e-Hayat", "Umera Ahmad", "978-9690024114", "Urdu Literature", "The sequel to Peer-e-Kamil delving deeper into ethical leadership, family, and purpose.", "Ilm-o-Irfan", 2022, 5, 3, 51, "#059669", "#8b5cf6"),
    ("Jannat Kay Pattay", "Nimra Ahmad", "978-9696370109", "Urdu Literature", "A gripping Urdu novel blending mystery, values, courage, and self-discovery.", "Ilm-o-Irfan", 2022, 6, 4, 64, "#16a34a", "#06b6d4"),
    ("Zavia", "Ashfaq Ahmad", "978-9693513455", "Urdu Literature", "Heartwarming essays and stories on wisdom, gratitude, and everyday spirituality.", "Sang-e-Meel", 2021, 4, 2, 45, "#047857", "#3b82f6"),
    ("Mirat-ul-Uroos", "Deputy Nazir Ahmad", "978-9693501889", "Urdu Literature", "The pioneering classic of Urdu fiction highlighting education, character, and wisdom.", "Sang-e-Meel", 2020, 3, 2, 27, "#10b981", "#4f46e5"),

    # Story Books (6)
    ("Harry Potter and the Philosopher's Stone", "J.K. Rowling", "978-0747532699", "Story Books", "A young wizard discovers his magical heritage and begins his adventures at Hogwarts.", "Bloomsbury", 2022, 6, 3, 75, "#7c3aed", "#ec4899"),
    ("Alice's Adventures in Wonderland", "Lewis Carroll", "978-0141439761", "Story Books", "Alice tumbles down a rabbit hole into a whimsical world of wonder and riddles.", "Penguin Classics", 2020, 5, 4, 38, "#06b6d4", "#8b5cf6"),
    ("The Little Prince", "Antoine de Saint-Exupery", "978-0156012195", "Story Books", "A poetic story of a pilot stranded in the desert who meets a young prince from another planet.", "Harcourt", 2021, 5, 4, 46, "#f59e0b", "#3b82f6"),
    ("The Jungle Book", "Rudyard Kipling", "978-0141325293", "Story Books", "Classic adventure stories of Mowgli raised by wolves in the Indian jungle.", "Puffin Classics", 2020, 4, 3, 31, "#16a34a", "#eab308"),
    ("Charlotte's Web", "E.B. White", "978-0064400558", "Story Books", "A heartwarming story of friendship between a pig named Wilbur and a clever spider.", "HarperCollins", 2021, 4, 4, 29, "#ec4899", "#f59e0b"),
    ("The Chronicles of Narnia", "C.S. Lewis", "978-0064471190", "Story Books", "Four siblings step through a wardrobe into the enchanted land of Narnia.", "HarperCollins", 2022, 4, 1, 43, "#4f46e5", "#06b6d4"),

    # History & Islamic (5)
    ("Sapiens: A Brief History of Humankind", "Yuval Noah Harari", "978-0062316097", "History & Islamic", "An engaging journey through human history from early societies to the modern age.", "Harper", 2022, 5, 3, 59, "#0d9488", "#3b82f6"),
    ("Ar-Raheeq Al-Makhtum (The Sealed Nectar)", "Safiur Rahman Mubarakpuri", "978-9960899558", "History & Islamic", "An acclaimed, authentic biography of Prophet Muhammad (PBUH) detailing his life and character.", "Darussalam", 2021, 6, 4, 63, "#10b981", "#047857"),
    ("The Silk Roads: A New History of the World", "Peter Frankopan", "978-1101912379", "History & Islamic", "A sweeping history centered on the trade routes linking East and West.", "Vintage", 2021, 4, 2, 34, "#b45309", "#7c3aed"),
    ("Seerat-un-Nabi (PBUH)", "Allama Shibli Nomani", "978-9693505009", "History & Islamic", "A monumental classical scholarly work on Islamic history and prophetic biography.", "Idara-e-Islamiat", 2020, 4, 3, 40, "#059669", "#0f172a"),
    ("Guns, Germs, and Steel", "Jared Diamond", "978-0393354324", "History & Islamic", "Explores how geography and environment shaped the fates of human civilizations.", "W. W. Norton", 2020, 3, 2, 26, "#0284c7", "#1e293b"),

    # Science & Self-Help (5)
    ("Atomic Habits", "James Clear", "978-0735211292", "Science & Self-Help", "An easy and proven way to build good habits, break bad ones, and master tiny behaviors.", "Avery", 2023, 7, 4, 78, "#6366f1", "#06b6d4"),
    ("A Brief History of Time", "Stephen Hawking", "978-0553380163", "Science & Self-Help", "From the Big Bang to black holes: a landmark journey through modern cosmology.", "Bantam", 2021, 5, 3, 47, "#1e3a8a", "#8b5cf6"),
    ("Thinking, Fast and Slow", "Daniel Kahneman", "978-0374533557", "Science & Self-Help", "Explores the two systems that drive how we think, judge, and make decisions.", "FSG", 2021, 4, 2, 39, "#0891b2", "#4f46e5"),
    ("Cosmos", "Carl Sagan", "978-0345539434", "Science & Self-Help", "A lyrical celebration of astronomy, science, and humanity's place in the universe.", "Ballantine", 2020, 4, 3, 35, "#312e81", "#06b6d4"),
    ("Deep Work", "Cal Newport", "978-1455586691", "Science & Self-Help", "Rules for focused success in a distracted world of constant notifications.", "Grand Central", 2022, 5, 0, 44, "#4338ca", "#ec4899"),

    # Python Programming (5)
    ("Python Crash Course", "Eric Matthes", "978-1593279288", "Python Programming", "A hands-on, project-based introduction to programming in Python for beginners.", "No Starch Press", 2023, 6, 4, 34, "#7c3aed", "#3b82f6"),
    ("Fluent Python", "Luciano Ramalho", "978-1492056355", "Python Programming", "Clear, concise, and effective programming in Python with deep dives into data models and concurrency.", "O'Reilly Media", 2022, 4, 2, 29, "#6d28d9", "#4f46e5"),
    ("Automate the Boring Stuff with Python", "Al Sweigart", "978-1593279929", "Python Programming", "Practical programming for total beginners covering file automation, web scraping, and spreadsheets.", "No Starch Press", 2021, 5, 3, 41, "#8b5cf6", "#06b6d4"),
    ("Effective Python: 90 Specific Ways", "Brett Slatkin", "978-0134853987", "Python Programming", "Actionable guidelines and best practices for writing Pythonic, maintainable production code.", "Addison-Wesley", 2022, 3, 0, 27, "#5b21b6", "#7c3aed"),
    ("Python for Data Analysis", "Wes McKinney", "978-1098104030", "Python Programming", "Data wrangling with pandas, NumPy, and Jupyter for scientific and analytical computing.", "O'Reilly Media", 2023, 5, 4, 24, "#4c1d95", "#2563eb"),

    # Artificial Intelligence (5)
    ("Artificial Intelligence: A Modern Approach", "Stuart Russell & Peter Norvig", "978-0134610993", "Artificial Intelligence", "The definitive textbook on intelligent agents, search, planning, reasoning, and machine learning.", "Pearson", 2022, 5, 2, 46, "#9333ea", "#4f46e5"),
    ("Hands-On Machine Learning with Scikit-Learn & PyTorch", "Aurelien Geron", "978-1098125974", "Artificial Intelligence", "Concepts, tools, and techniques to build intelligent systems from regression to transformers.", "O'Reilly Media", 2023, 6, 3, 52, "#7e22ce", "#ec4899"),
    ("Building Agentic AI Systems", "Anjanava Biswas", "978-1835884522", "Artificial Intelligence", "Design and implement autonomous tool-using AI agents, planners, and multi-agent orchestrators.", "Packt Publishing", 2025, 4, 3, 31, "#6d28d9", "#06b6d4"),
    ("Deep Learning", "Ian Goodfellow", "978-0262035613", "Artificial Intelligence", "Comprehensive mathematical and algorithmic foundations of deep neural networks.", "MIT Press", 2020, 3, 0, 38, "#581c87", "#7c3aed"),
    ("Natural Language Processing with Transformers", "Lewis Tunstall", "978-1098136796", "Artificial Intelligence", "Building language applications with Hugging Face, attention models, and large language models.", "O'Reilly Media", 2022, 4, 2, 26, "#a855f7", "#6366f1"),

    # Web Development (5)
    ("JavaScript for Beginners", "Mark Myers", "978-1497408184", "Web Development", "A smarter, interactive way to learn JavaScript fundamentals, DOM manipulation, and async code.", "CreateSpace", 2022, 5, 3, 35, "#4f46e5", "#06b6d4"),
    ("Eloquent JavaScript", "Marijn Haverbeke", "978-1718504103", "Web Development", "A modern introduction to programming in JavaScript covering functions, async, and Node/browser APIs.", "No Starch Press", 2024, 5, 4, 30, "#6366f1", "#8b5cf6"),
    ("Flask Web Development", "Miguel Grinberg", "978-1491991732", "Web Development", "Developing scalable web applications and RESTful APIs with Python and Flask.", "O'Reilly Media", 2022, 4, 2, 28, "#3b82f6", "#7c3aed"),
    ("HTML and CSS: Design and Build Websites", "Jon Duckett", "978-1118008188", "Web Development", "Visual, beginner-friendly guide to semantic HTML5, responsive CSS3, and modern layout design.", "Wiley", 2021, 6, 5, 22, "#ec4899", "#8b5cf6"),
    ("You Don't Know JS Yet", "Kyle Simpson", "978-1098124045", "Web Development", "Deep dive into JavaScript scope, closures, prototypes, and asynchronous execution.", "O'Reilly Media", 2023, 4, 0, 25, "#4338ca", "#06b6d4"),

    # Data Science & Databases (6)
    ("Data Science from Scratch", "Joel Grus", "978-1492041139", "Data Science", "First principles with Python: linear algebra, statistics, probability, and machine learning.", "O'Reilly Media", 2021, 4, 3, 23, "#0891b2", "#6366f1"),
    ("Designing Data-Intensive Applications", "Martin Kleppmann", "978-1449373320", "Data Science", "The big ideas behind reliable, scalable, and maintainable distributed data systems.", "O'Reilly Media", 2023, 5, 1, 48, "#2563eb", "#7c3aed"),
    ("Grokking Algorithms", "Aditya Bhargava", "978-1617292231", "Data Science", "An illustrated, beginner-friendly guide to algorithms and problem solving.", "Manning", 2024, 6, 4, 39, "#10b981", "#3b82f6"),
    ("MongoDB: The Definitive Guide", "Shannon Bradshaw", "978-1491954461", "Databases", "Powerful and scalable data storage with MongoDB schema design, aggregation, and indexing.", "O'Reilly Media", 2022, 5, 3, 33, "#16a34a", "#059669"),
    ("SQL Queries for Mere Mortals", "John L. Viescas", "978-0134858333", "Databases", "Hands-on guide to writing accurate, performant relational database queries.", "Addison-Wesley", 2020, 4, 4, 14, "#f59e0b", "#ef4444"),
    ("High Performance MySQL", "Silvia Botros", "978-1492080510", "Databases", "Optimization, backups, replication, and scaling for production relational databases.", "O'Reilly Media", 2022, 3, 0, 15, "#b45309", "#8b5cf6"),
]

SEED_USERS = [
    ("ADM-001", "Dr. Elena Vance", "admin@smartlibrary.edu", "Admin@123", "admin", ["Library Systems", "Literature"], ["English Novels", "Artificial Intelligence"]),
    ("STU-2026-001", "Alex Morgan", "alex.morgan@university.edu", "Student@123", "student", ["Python", "English Novels", "Urdu Literature"], ["Python Programming", "English Novels", "Urdu Literature"]),
    ("STU-2026-002", "Priya Sharma", "priya.sharma@university.edu", "Student@123", "student", ["Machine Learning", "Story Books"], ["Artificial Intelligence", "Story Books"]),
    ("STU-2026-003", "Liam Chen", "liam.chen@university.edu", "Student@123", "student", ["JavaScript", "History"], ["Web Development", "History & Islamic"]),
    ("STU-2026-004", "Sofia Martinez", "sofia.martinez@university.edu", "Student@123", "student", ["Algorithms", "Self-Help"], ["Data Science", "Science & Self-Help"]),
    ("STU-2026-005", "Noah Williams", "noah.williams@university.edu", "Student@123", "student", ["MongoDB", "Novels"], ["Databases", "English Novels"]),
    ("STU-2026-006", "Aisha Patel", "aisha.patel@university.edu", "Student@123", "student", ["Urdu Novels", "Islamic History"], ["Urdu Literature", "History & Islamic"]),
    ("STU-2026-007", "Ethan Brooks", "ethan.brooks@university.edu", "Student@123", "student", ["Cosmology", "Habits"], ["Science & Self-Help", "English Novels"]),
    ("STU-2026-008", "Maya Lin", "maya.lin@university.edu", "Student@123", "student", ["Deep Learning", "Classics"], ["Artificial Intelligence", "Story Books"]),
    ("STU-2026-009", "Lucas Rossi", "lucas.rossi@university.edu", "Student@123", "student", ["HTML", "Story Books"], ["Web Development", "Story Books"]),
    ("STU-2026-010", "Zara Khan", "zara.khan@university.edu", "Student@123", "student", ["Urdu Literature", "Data Science"], ["Urdu Literature", "Data Science"]),
]


def seed_database(reset: bool = False) -> dict:
    """Seed MongoDB with multi-genre categories, books (with full chapters), users, and borrowings."""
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

    for cat in CATEGORIES:
        db.categories.update_one(
            {"name": cat["name"]},
            {"$set": {**cat, "created_date": now}},
            upsert=True,
        )

    book_docs = []
    for idx, b in enumerate(SEED_BOOKS):
        title, author, isbn, category, desc, publisher, year, total, avail, borrow_cnt, c1, c2 = b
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
        doc["chapters"] = _build_full_chapters(title, author, category, desc)
        book_docs.append(doc)

    if book_docs:
        db.books.insert_many(book_docs)

    all_books = {b["title"]: b for b in db.books.find({})}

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

    sample_borrows = [
        ("alex.morgan@university.edu", "Python Crash Course", 25, 11, 12, "returned"),
        ("alex.morgan@university.edu", "Peer-e-Kamil (The Perfect Mentor)", 18, 4, 6, "returned"),
        ("alex.morgan@university.edu", "Pride and Prejudice", 5, -9, None, "active"),
        ("alex.morgan@university.edu", "Atomic Habits", 2, -12, None, "active"),
        ("priya.sharma@university.edu", "Hands-On Machine Learning with Scikit-Learn & PyTorch", 20, 6, None, "active"),
        ("priya.sharma@university.edu", "Harry Potter and the Philosopher's Stone", 12, -2, None, "active"),
        ("liam.chen@university.edu", "Flask Web Development", 4, -10, None, "active"),
        ("liam.chen@university.edu", "You Don't Know JS Yet", 19, 5, None, "active"),
        ("sofia.martinez@university.edu", "Grokking Algorithms", 10, -4, None, "active"),
        ("noah.williams@university.edu", "MongoDB: The Definitive Guide", 6, -8, None, "active"),
        ("noah.williams@university.edu", "Designing Data-Intensive Applications", 22, 8, None, "active"),
        ("aisha.patel@university.edu", "Raja Gidh", 3, -11, None, "active"),
        ("ethan.brooks@university.edu", "The Alchemist", 12, -2, None, "active"),
        ("maya.lin@university.edu", "Deep Learning", 16, 2, None, "active"),
        ("zara.khan@university.edu", "Jannat Kay Pattay", 1, -13, None, "active"),
    ]

    borrowing_docs = []
    for email, title, borrowed_days_ago, due_days_ago, returned_days_ago, status in sample_borrows:
        user = all_users.get(email)
        book = all_books.get(title)
        if not user or not book:
            continue
        borrowing_docs.append(
            {
                "user_id": user["_id"],
                "student_id": user["student_id"],
                "student_name": user["full_name"],
                "book_id": book["_id"],
                "book_title": book["title"],
                "book_author": book["author"],
                "book_category": book["category"],
                "borrow_date": now - timedelta(days=borrowed_days_ago),
                "due_date": now - timedelta(days=due_days_ago),
                "return_date": (now - timedelta(days=returned_days_ago)) if returned_days_ago is not None else None,
                "status": status,
                "current_chapter": 1,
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
