import os

# Base directory of the project (traffic_logger/)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration class. Settings common to all environments."""

    # Secret key used for session signing and CSRF protection.
    # In production, override this with a strong random value via environment variable.
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

    # SQLite database file path — stored at project root
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(BASE_DIR, 'database.db')}"
    )

    # Disable modification tracking to save memory (not needed with SQLAlchemy 2.x)
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Folder where QR code images will be saved (inside static/)
    QR_CODE_DIR = os.path.join(BASE_DIR, "static", "qr_codes")

    # Ensure the QR code directory exists on startup
    os.makedirs(QR_CODE_DIR, exist_ok=True)


class DevelopmentConfig(Config):
    """Development-specific settings."""
    DEBUG = True


class ProductionConfig(Config):
    """Production-specific settings."""
    DEBUG = False


# Map config name strings to config classes (used in app.py)
config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
