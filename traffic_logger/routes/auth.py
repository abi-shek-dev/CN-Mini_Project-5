from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, session
)
from werkzeug.security import check_password_hash
from models import Officer

# ── Blueprint definition ──────────────────────────────────────────────────────
# All auth routes are prefixed with no extra URL prefix (login/logout at root level)
auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """
    GET  → Show the login form.
    POST → Validate credentials and start a session.
    """
    # Redirect already-authenticated users straight to history
    if session.get("officer_id"):
        return redirect(url_for("main.history"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        # Basic input validation
        if not username or not password:
            flash("Both username and password are required.", "warning")
            return render_template("login.html")

        # Look up officer in the database
        officer = Officer.query.filter_by(username=username).first()

        if officer and check_password_hash(officer.password_hash, password):
            # Store officer info in session (session is server-side signed via SECRET_KEY)
            session["officer_id"] = officer.id
            session["officer_name"] = officer.full_name
            flash(f"Welcome back, {officer.full_name}! 👮", "success")
            return redirect(url_for("main.history"))
        else:
            flash("Invalid username or password. Please try again.", "danger")

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    """Clear the session and redirect to the login page."""
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("auth.login"))
