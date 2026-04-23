# 🚦 Smart Traffic Violation Logger

A **production-ready Flask web application** for traffic officers to log, manage, and track traffic violations — with QR-code-based public status tracking and session-based authentication.

---

## ✨ Features

| Feature | Details |
|---|---|
| 🔐 **Officer Login** | Session-based authentication with hashed passwords |
| ➕ **Add Violation** | Form with dropdown, location, date picker, and fine amount |
| 📋 **Violation History** | Searchable, filterable table with all logged records |
| ✅ **Mark as Paid** | One-click status update with confirmation modal |
| 📷 **QR Code Generation** | Auto-generates a scannable QR per violation on save |
| 🌐 **Public Status Page** | Anyone with the QR link can view violation status — no login needed |
| 💬 **Flash Messages** | Success / error / info feedback on every action |
| 📱 **Responsive UI** | Bootstrap 5 + custom dark glassmorphism design |

---

## 📁 Project Structure

```
CN-Mini-Project-5/
├── traffic_logger/
│   ├── app.py              # Application factory & entry point
│   ├── config.py           # Environment-based configuration
│   ├── models.py           # SQLAlchemy ORM models (Officer, Violation)
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py         # Blueprint: /login, /logout
│   │   └── main.py         # Blueprint: /, /add, /history, /status/<id>
│   ├── templates/
│   │   ├── base.html       # Shared layout (navbar, flash, footer)
│   │   ├── login.html      # Officer login page
│   │   ├── add.html        # Add violation form
│   │   ├── history.html    # Violation history + search/filter table
│   │   └── status.html     # Public violation status page
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css   # Custom dark theme stylesheet
│   │   └── qr_codes/       # Auto-generated QR code images (gitignored)
│   └── database.db         # SQLite database (auto-created on first run)
├── .gitignore
└── README.md
```

---

## ⚙️ Tech Stack

- **Backend:** Python 3.x, Flask, Flask-SQLAlchemy
- **Database:** SQLite (via SQLAlchemy ORM)
- **Auth:** Session-based, Werkzeug password hashing
- **QR Codes:** `qrcode[pil]` + Pillow
- **Frontend:** Jinja2 templates, Bootstrap 5, custom CSS
- **Routing:** Flask Blueprints (`auth`, `main`)

---

## 🚀 Installation & Setup

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd CN-Mini-Project-5
```

### 2. Create and activate a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install flask flask-sqlalchemy qrcode[pil] pillow
```

### 4. Run the application

```bash
cd traffic_logger
python app.py
```

### 5. Open in browser

```
http://127.0.0.1:5000
```

> **Default login credentials:**
> - Username: `admin`
> - Password: `admin123`

The database and default officer account are created automatically on the first run.

---

## 🗺️ Route Reference

| Method | Route | Access | Description |
|---|---|---|---|
| `GET` | `/` | Any | Redirects to history or login |
| `GET/POST` | `/login` | Public | Officer login |
| `GET` | `/logout` | Officer | Clear session & logout |
| `GET/POST` | `/add` | Officer | Add a new violation |
| `GET` | `/history` | Officer | View & filter all violations |
| `POST` | `/mark_paid/<id>` | Officer | Mark violation as Paid |
| `GET` | `/status/<id>` | Public | Public violation status page |

---

## 🎨 UI Highlights

- **Dark glassmorphism** design with indigo/purple gradients
- **Animated page entries** via CSS `fadeUp` keyframes
- **QR hover popover** — hover over any QR thumbnail in the table to preview
- **Quick-fill fine badges** on the Add Violation page
- **Responsive** on mobile, tablet, and desktop

---

## 🔒 Security Notes

- Passwords are hashed using **Werkzeug's `generate_password_hash`** (PBKDF2-HMAC-SHA256)
- Protected routes use a `@login_required` decorator
- The `SECRET_KEY` should be set via environment variable in production:
  ```bash
  export SECRET_KEY="your-random-secret-key-here"
  ```
- Use a production WSGI server (e.g. **Gunicorn**) instead of the Flask dev server in production

---

## 📦 Dependencies

```
flask
flask-sqlalchemy
qrcode[pil]
pillow
werkzeug        # bundled with Flask
```

---

## 📄 License

This project was built as a **Computer Networks Mini Project (CN-Mini-Project-5)**.  
Free to use and modify for educational purposes.
