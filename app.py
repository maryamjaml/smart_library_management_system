"""Main Flask application factory and page router for Smart Library AI Agent."""

from flask import Flask, jsonify, render_template, request
from flask_bcrypt import Bcrypt
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from config import Config
from database.connection import DatabaseConnectionError, check_db_health
from database.seed import seed_database
from routes.admin_routes import admin_bp
from routes.agent_routes import agent_bp
from routes.auth_routes import auth_bp
from routes.book_routes import book_bp
from routes.borrowing_routes import borrowing_bp
from routes.student_routes import student_bp


def create_app(testing: bool = False) -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_object(Config)
    if testing:
        app.config["TESTING"] = True

    CORS(app, resources={r"/api/*": {"origins": "*"}})
    JWTManager(app)
    Bcrypt(app)

    limiter = Limiter(
        get_remote_address,
        app=app,
        storage_uri=Config.RATELIMIT_STORAGE_URI,
        default_limits=["300 per minute"],
    )
    if not testing:
        limiter.limit("30 per minute")(auth_bp)
        limiter.limit("40 per minute")(agent_bp)

    # Register API blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(book_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(borrowing_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(agent_bp)

    # Health check endpoint
    @app.get("/api/health")
    def health():
        db_status = check_db_health()
        ai_mode = (
            "gemini"
            if (Config.AI_PROVIDER == "gemini" and Config.GEMINI_API_KEY)
            else "rule_based"
        )
        code = 200 if db_status.get("connected") else 503
        return jsonify({"status": "ok" if code == 200 else "degraded", "database": db_status, "ai_mode": ai_mode}), code

    # Global error handlers
    @app.errorhandler(DatabaseConnectionError)
    def handle_db_error(exc):
        return jsonify({"error": str(exc)}), 503

    @app.errorhandler(404)
    def handle_404(exc):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Endpoint not found."}), 404
        return render_template("dashboard.html"), 404

    @app.errorhandler(429)
    def handle_rate_limit(exc):
        return jsonify({"error": "Too many requests. Please slow down and try again shortly."}), 429

    # Frontend Page Routes
    @app.get("/")
    @app.get("/dashboard")
    def page_dashboard():
        return render_template("dashboard.html")

    @app.get("/login")
    def page_login():
        return render_template("login.html")

    @app.get("/register")
    def page_register():
        return render_template("register.html")

    @app.get("/chat")
    def page_chat():
        return render_template("chat.html")

    @app.get("/books")
    def page_books():
        return render_template("books.html")

    @app.get("/students")
    def page_students():
        return render_template("students.html")

    @app.get("/borrowing")
    def page_borrowing():
        return render_template("borrowing.html")

    @app.get("/reader/<borrowing_id>")
    def page_reader(borrowing_id):
        return render_template("reader.html", borrowing_id=borrowing_id)

    @app.get("/workflow")
    def page_workflow():
        return render_template("workflow.html")

    @app.get("/activities")
    def page_activities():
        return render_template("activities.html")

    @app.get("/admin")
    def page_admin():
        return render_template("admin.html")

    # Seed initial data if database is empty and reachable
    if not testing:
        try:
            seed_database(reset=False)
        except Exception:
            pass

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=Config.PORT, debug=Config.FLASK_ENV == "development")
