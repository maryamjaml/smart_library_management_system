# Smart Library AI Agent

An Intelligent, Tool-Based Agentic AI Library Management System built with **Python 3**, **Flask**, **MongoDB**, **Google Gemini API** (with rule-based fallback), **Bootstrap 5**, and **Chart.js**.

## Key Features
- **Agentic AI Engine**: Request understanding, multi-step execution planning, 10 independent MongoDB-backed Python tools, loop-controlled orchestration (`AGENT_MAX_STEPS`), grounded response generation, and real execution activity logging.
- **10 Independent Agent Tools**: `search_books`, `check_book_availability`, `recommend_books`, `get_borrowing_history`, `get_student_profile`, `get_popular_books`, `borrow_book`, `return_book`, `search_by_category`, `get_overdue_books`.
- **Real-Time SaaS Dashboard**: Live MongoDB statistics and 4 Chart.js visualizations (Weekly Borrowing Activity, Monthly Trends, Most Popular Books, Category Distribution).
- **Atomic Borrowing & Returns**: Conditional atomic MongoDB updates prevent negative copies, duplicate active borrows, and double returns.
- **Security & RBAC**: JWT authentication, Bcrypt password hashing, role-based access control (`student` vs `admin`), rate limiting, and token-derived identity.
- **Agent Activity Monitor & Workflow Visualization**: Live step-by-step execution timeline and interactive architecture flowchart.

## Project Structure
```
smart_library_ai_agent/
├── app.py
├── config.py
├── requirements.txt
├── .env.example
├── README.md
├── database/
│   ├── connection.py
│   └── seed.py
├── models/
│   ├── user_model.py
│   ├── book_model.py
│   └── borrowing_model.py
├── agent/
│   ├── orchestrator.py
│   ├── planner.py
│   ├── intent_detector.py
│   ├── response_generator.py
│   └── tools/
│       ├── __init__.py
│       ├── search_books.py
│       ├── availability.py
│       ├── recommendations.py
│       ├── borrowing_history.py
│       ├── student_profile.py
│       ├── borrow_book.py
│       ├── return_book.py
│       └── overdue_books.py
├── routes/
│   ├── decorators.py
│   ├── auth_routes.py
│   ├── book_routes.py
│   ├── student_routes.py
│   ├── borrowing_routes.py
│   ├── admin_routes.py
│   └── agent_routes.py
├── services/
│   ├── book_service.py
│   ├── borrowing_service.py
│   └── analytics_service.py
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── chat.html
│   ├── books.html
│   ├── borrowing.html
│   ├── students.html
│   ├── activities.html
│   ├── workflow.html
│   └── admin.html
├── static/
│   ├── css/style.css
│   └── js/api.js
└── tests/
    ├── conftest.py
    ├── test_agent.py
    ├── test_books.py
    └── test_borrowing.py
```

## Installation & Setup

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment variables**:
   Copy `.env.example` to `.env` and update `MONGO_URI` and (optionally) `GEMINI_API_KEY`:
   ```bash
   cp .env.example .env
   ```
   If `GEMINI_API_KEY` is left empty, the application automatically runs using its built-in rule-based NLU & response formatter.

3. **Ensure MongoDB is running**:
   - Local MongoDB: `mongodb://localhost:27017/smart_library_ai`
   - Or MongoDB Atlas connection string in `MONGO_URI`.

4. **Initialize & Seed MongoDB**:
   ```bash
   python -m database.seed --reset
   ```
   Demo credentials:
   - **Student**: `alex.morgan@university.edu` / `Student@123`
   - **Admin**: `admin@smartlibrary.edu` / `Admin@123`

5. **Run the Application**:
   ```bash
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your browser.

6. **Run Tests**:
   ```bash
   python -m pytest -v
   ```
