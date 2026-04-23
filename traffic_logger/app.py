from flask import Flask
from config import config_map
from models import db
import os


def create_app(config_name="default"):
    """
    Application factory function.
    Creates and configures the Flask app, registers blueprints,
    and ensures the database tables exist.
    """
    app = Flask(__name__)

    # ── Load configuration ──────────────────────────────────────────────────
    app.config.from_object(config_map[config_name])

    # ── Initialize extensions ────────────────────────────────────────────────
    db.init_app(app)

    # ── Register Blueprints ──────────────────────────────────────────────────
    from routes.auth import auth_bp
    from routes.main import main_bp

    app.register_blueprint(auth_bp)   # Handles /login, /logout
    app.register_blueprint(main_bp)   # Handles /, /add, /history, /status/<id>

    # ── Context processors ────────────────────────────────────────────────────
    @app.context_processor
    def inject_globals():
        """Inject commonly-needed variables into every Jinja2 template context."""
        from datetime import datetime
        return {"now": datetime.utcnow()}

    # ── Create database tables (if they don't exist) ─────────────────────────
    with app.app_context():
        db.create_all()
        _seed_default_officer()  # Add a default officer on first run

    return app


def _seed_default_officer():
    """
    Seeds the database with a default officer account if none exist.
    Default credentials: username='admin', password='admin123'
    """
    from models import Officer
    from werkzeug.security import generate_password_hash

    if Officer.query.count() == 0:
        default_officer = Officer(
            username="admin",
            password_hash=generate_password_hash("admin123"),
            full_name="Admin Officer"
        )
        db.session.add(default_officer)
        db.session.commit()
        print("[INFO] Default officer created -> username: admin | password: admin123")


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    flask_app = create_app("development")
    flask_app.run(debug=True, port=5000)
