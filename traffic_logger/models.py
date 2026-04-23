from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# SQLAlchemy instance — initialized here, bound to app in app.py (application factory pattern)
db = SQLAlchemy()


class Officer(db.Model):
    """Represents a traffic officer who can log violations."""
    __tablename__ = "officers"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    # Stores hashed password — NEVER store plaintext passwords
    password_hash = db.Column(db.String(200), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # One officer can log many violations
    violations = db.relationship("Violation", backref="officer", lazy=True)

    def __repr__(self):
        return f"<Officer {self.username}>"


class Violation(db.Model):
    """Represents a single traffic violation record."""
    __tablename__ = "violations"

    id = db.Column(db.Integer, primary_key=True)

    # Vehicle identification
    vehicle_number = db.Column(db.String(20), nullable=False)

    # Type of violation (e.g., Speeding, Red Light, etc.)
    violation_type = db.Column(db.String(100), nullable=False)

    # Location where the violation occurred
    location = db.Column(db.String(200), nullable=False)

    # Date of the violation
    violation_date = db.Column(db.Date, nullable=False)

    # Monetary fine in local currency
    fine_amount = db.Column(db.Float, nullable=False)

    # Payment status — defaults to "Unpaid"
    status = db.Column(db.String(20), nullable=False, default="Unpaid")

    # Timestamp of record creation
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Foreign key linking to the officer who created this record
    officer_id = db.Column(db.Integer, db.ForeignKey("officers.id"), nullable=False)

    # Path to the generated QR code image (relative to static/)
    qr_code_path = db.Column(db.String(200), nullable=True)

    def __repr__(self):
        return f"<Violation {self.vehicle_number} - {self.violation_type}>"
