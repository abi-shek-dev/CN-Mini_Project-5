import os
import qrcode
from datetime import date, datetime
from functools import wraps

from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, session,
    current_app, abort
)
from models import db, Violation, Officer

# ── Blueprint definition ──────────────────────────────────────────────────────
main_bp = Blueprint("main", __name__)

# All possible violation types shown in the dropdown
VIOLATION_TYPES = [
    "Speeding",
    "Red Light Jump",
    "No Helmet",
    "No Seatbelt",
    "Drunk Driving",
    "Wrong Way Driving",
    "Illegal Parking",
    "Using Phone While Driving",
    "Overloading",
    "No Valid License",
    "No Insurance",
    "Reckless Driving",
]


# ── Authentication decorator ──────────────────────────────────────────────────
def login_required(f):
    """
    Decorator that protects routes requiring an authenticated session.
    Redirects unauthenticated users to the login page.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("officer_id"):
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated_function


# ── Helper: Generate QR Code ──────────────────────────────────────────────────
def generate_qr_code(violation_id, base_url):
    """
    Generates a QR code image for the given violation ID.

    Args:
        violation_id: The database ID of the violation.
        base_url: The base URL of the app (e.g. http://127.0.0.1:5000).

    Returns:
        Relative path to the saved QR code image (relative to static/).
    """
    # Build the full public URL for this violation's status page
    status_url = f"{base_url}/status/{violation_id}"

    # Create QR code with high error correction for readability
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(status_url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="#1a1a2e", back_color="white")

    # Save to static/qr_codes/violation_<id>.png
    filename = f"violation_{violation_id}.png"
    save_path = os.path.join(current_app.config["QR_CODE_DIR"], filename)
    img.save(save_path)

    # Return only the relative path stored in the DB (used in url_for('static', ...))
    return f"qr_codes/{filename}"


# ── Routes ─────────────────────────────────────────────────────────────────────

@main_bp.route("/")
def index():
    """Root route — redirect to history if logged in, otherwise to login."""
    if session.get("officer_id"):
        return redirect(url_for("main.history"))
    return redirect(url_for("auth.login"))


@main_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_violation():
    """
    GET  → Display the Add Violation form.
    POST → Validate, save to DB, generate QR code, flash success.
    """
    if request.method == "POST":
        # ── Extract form fields ───────────────────────────────────────────
        vehicle_number = request.form.get("vehicle_number", "").strip().upper()
        violation_type = request.form.get("violation_type", "").strip()
        location = request.form.get("location", "").strip()
        violation_date_str = request.form.get("violation_date", "").strip()
        fine_amount_str = request.form.get("fine_amount", "").strip()

        # ── Server-side validation ────────────────────────────────────────
        errors = []

        if not vehicle_number:
            errors.append("Vehicle number is required.")
        if violation_type not in VIOLATION_TYPES:
            errors.append("Please select a valid violation type.")
        if not location:
            errors.append("Location is required.")
        if not violation_date_str:
            errors.append("Violation date is required.")

        try:
            fine_amount = float(fine_amount_str)
            if fine_amount <= 0:
                errors.append("Fine amount must be a positive number.")
        except ValueError:
            errors.append("Fine amount must be a valid number.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "add.html",
                violation_types=VIOLATION_TYPES,
                today=date.today().isoformat()
            )

        # Parse the date string
        try:
            violation_date = datetime.strptime(violation_date_str, "%Y-%m-%d").date()
        except ValueError:
            flash("Invalid date format. Use YYYY-MM-DD.", "danger")
            return render_template(
                "add.html",
                violation_types=VIOLATION_TYPES,
                today=date.today().isoformat()
            )

        # ── Create and save the violation record ──────────────────────────
        new_violation = Violation(
            vehicle_number=vehicle_number,
            violation_type=violation_type,
            location=location,
            violation_date=violation_date,
            fine_amount=fine_amount,
            status="Unpaid",
            officer_id=session["officer_id"]
        )
        db.session.add(new_violation)
        db.session.commit()  # Commit first to get the auto-generated ID

        # ── Generate QR code now that we have the ID ──────────────────────
        base_url = request.host_url.rstrip("/")
        qr_path = generate_qr_code(new_violation.id, base_url)
        new_violation.qr_code_path = qr_path
        db.session.commit()

        flash(
            f"✅ Violation for <strong>{vehicle_number}</strong> logged successfully! "
            f"QR code generated.",
            "success"
        )
        return redirect(url_for("main.history"))

    # GET — render empty form with today's date pre-filled
    return render_template(
        "add.html",
        violation_types=VIOLATION_TYPES,
        today=date.today().isoformat()
    )


@main_bp.route("/history")
@login_required
def history():
    """
    Display all violations with optional search and filters:
    - Search by vehicle number
    - Filter by date, status, violation type
    """
    # ── Read query params ─────────────────────────────────────────────────
    search_vehicle = request.args.get("vehicle", "").strip().upper()
    filter_status = request.args.get("status", "").strip()
    filter_type = request.args.get("violation_type", "").strip()
    filter_date = request.args.get("date", "").strip()

    # ── Build filtered query ──────────────────────────────────────────────
    query = Violation.query

    if search_vehicle:
        query = query.filter(Violation.vehicle_number.ilike(f"%{search_vehicle}%"))
    if filter_status and filter_status in ("Paid", "Unpaid"):
        query = query.filter(Violation.status == filter_status)
    if filter_type and filter_type in VIOLATION_TYPES:
        query = query.filter(Violation.violation_type == filter_type)
    if filter_date:
        try:
            parsed_date = datetime.strptime(filter_date, "%Y-%m-%d").date()
            query = query.filter(Violation.violation_date == parsed_date)
        except ValueError:
            flash("Invalid date filter — showing all results.", "warning")

    # Show newest violations first
    violations = query.order_by(Violation.created_at.desc()).all()

    return render_template(
        "history.html",
        violations=violations,
        violation_types=VIOLATION_TYPES,
        search_vehicle=search_vehicle,
        filter_status=filter_status,
        filter_type=filter_type,
        filter_date=filter_date,
    )


@main_bp.route("/mark_paid/<int:violation_id>", methods=["POST"])
@login_required
def mark_paid(violation_id):
    """
    Mark a violation as Paid.
    Only accessible via POST (form submission) to prevent CSRF via GET links.
    """
    violation = Violation.query.get_or_404(violation_id)

    if violation.status == "Paid":
        flash("This violation is already marked as Paid.", "info")
    else:
        violation.status = "Paid"
        db.session.commit()
        flash(
            f"✅ Violation #{violation_id} for {violation.vehicle_number} "
            f"marked as <strong>Paid</strong>.",
            "success"
        )

    return redirect(url_for("main.history"))


@main_bp.route("/status/<int:violation_id>")
def status_page(violation_id):
    """
    Public status page — no login required.
    Anyone with the QR code link can view the violation status.
    """
    violation = Violation.query.get_or_404(violation_id)
    return render_template("status.html", violation=violation)
