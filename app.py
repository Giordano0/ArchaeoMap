# Main Flask application for ArchaeoMap

import random
from cs50 import SQL
from flask import Flask, flash, jsonify, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import haversine, login_required

app = Flask(__name__)

# Configure session to use filesystem
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 library to use SQLite database
db = SQL("sqlite:///archaeology.db")

@app.after_request
def after_request(response):
    """Ensure responses are not cached."""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
def index():
    """Render main interactive map page."""
    categories = db.execute("SELECT DISTINCT category FROM sites ORDER BY category")
    eras = db.execute("SELECT DISTINCT era FROM sites ORDER BY era")
    return render_template("index.html", categories=categories, eras=eras)

@app.route("/api/sites")
def api_sites():
    """Return filtered sites as JSON for the interactive map"""
    category = request.args.get("category", "")
    era = request.args.get("era", "")
    search = request.args.get("search", "").strip()

    query = "SELECT * FROM sites WHERE 1=1"
    params = []

    if category:
        query += " AND category = ?"
        params.append(category)

    if era:
        query += " AND era = ?"
        params.append(era)

    if search:
        query += " AND (name LIKE ? OR municipality LIKE ? OR description LIKE ?)"
        like_term = f"%{search}%"
        params.extend([like_term, like_term, like_term])

    query += " ORDER BY name ASC"
    sites = db.execute(query, *params)

    # Include user's status if logged in
    user_statuses = {}
    if session.get("user_id"):
        rows = db.execute(
            "SELECT site_id, status FROM user_sites WHERE user_id = ?",
            session["user_id"]
        )
        user_statuses = {row["site_id"]: row["status"] for row in rows}

    for site in sites:
        site["user_status"] = user_statuses.get(site["id"])

    return jsonify(sites)

@app.route("/site/<int:site_id>", methods=["GET", "POST"])
def site_detail(site_id):
    """Display site details and handle user status/notes updates"""
    rows = db.execute(
        "SELECT sites.*, users.username AS author FROM sites LEFT JOIN users ON sites.created_by = users.id WHERE sites.id = ?",
        site_id
    )
    if not rows:
        flash("Archaeological site not found.", "danger")
        return redirect("/")

    site = rows[0]

    if request.method == "POST":
        if not session.get("user_id"):
            return redirect("/login")

        action = request.form.get("action")

        if action == "remove":
            db.execute(
                "DELETE FROM user_sites WHERE user_id = ? AND site_id = ?",
                session["user_id"],
                site_id
            )
            flash("Site removed from your list.", "info")
        else:
            status = request.form.get("status")
            notes = request.form.get("notes", "").strip()

            if status not in ("wishlist", "visited"):
                flash("Invalid state.", "danger")
                return redirect(f"/site/{site_id}")

            existing = db.execute(
                "SELECT * FROM user_sites WHERE user_id = ? AND site_id = ?",
                session["user_id"],
                site_id
            )
            if existing:
                db.execute(
                    "UPDATE user_sites SET status = ?, notes = ?, updated_at = CURRENT_TIMESTAMP WHERE user_id = ? AND site_id = ?",
                    status,
                    notes,
                    session["user_id"],
                    site_id
                )
            else:
                db.execute(
                    "INSERT INTO user_sites (user_id, site_id, status, notes) VALUES (?, ?, ?, ?)",
                    session["user_id"],
                    site_id,
                    status,
                    notes
                )
            flash("Preferences updated successfully!", "success")

        return redirect(f"/site/{site_id}")

    user_site = None
    if session.get("user_id"):
        us_rows = db.execute(
            "SELECT * FROM user_sites WHERE user_id = ? AND site_id = ?",
            session["user_id"],
            site_id
        )
        if us_rows:
            user_site = us_rows[0]

    return render_template("site.html", site=site, user_site=user_site)


@app.route("/add_site", methods=["GET", "POST"])
@login_required
def add_site():
    """Allow logged-in users to add a new archaeological site"""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        era = request.form.get("era", "").strip()
        municipality = request.form.get("municipality", "").strip()
        latitude = request.form.get("latitude", "").strip()
        longitude = request.form.get("longitude", "").strip()
        description = request.form.get("description", "").strip()
        image_url = request.form.get("image_url", "").strip()

        if not all([name, category, era, municipality, latitude, longitude, description]):
            flash("Fill in all required fields.", "danger")
            return redirect("/add_site")

        try:
            lat = float(latitude)
            lon = float(longitude)

            if not(-90 <= lat <= 90 and -180 <= lon <= 180):
                raise ValueError
        except ValueError:
            flash("Invalid geographic coordinates.", "danger")
            return redirect("/add_site")

        new_id = db.execute(
            """INSERT INTO sites (name, category, era, municipality, latitude, longitude, description, image_url, created_by)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            name,
            category,
            era,
            municipality,
            lat,
            lon,
            description,
            image_url if image_url else None,
            session["user_id"]
        )

        flash("New archaeological site added to the map!", "success")
        return redirect(f"/site/{new_id}")

    return render_template("add_site.html")


@app.route("/profile")
@login_required
def profile():
    """Show user exploration stats, saved sites, and quiz history"""
    user = db.execute("SELECT username FROM users WHERE id = ?", session["user_id"])[0]
    total_sites = db.execute("SELECT COUNT(*) AS count FROM sites")[0]["count"]

    visited = db.execute(
        """SELECT sites.*, user_sites.notes, user_sites.updated_at
           FROM user_sites JOIN sites ON user_sites.site_id = sites.id
           WHERE user_sites.user_id = ? AND user_sites.status = 'visited'
           ORDER BY user_sites.updated_at DESC""",
        session["user_id"]
    )

    wishlist = db.execute(
        """SELECT sites.*, user_sites.notes, user_sites.updated_at
           FROM user_sites JOIN sites ON user_sites.site_id = sites.id
           WHERE user_sites.user_id = ? AND user_sites.status = 'wishlist'
           ORDER BY user_sites.updated_at DESC""",
        session["user_id"]
    )

    quiz_history = db.execute(
        "SELECT * FROM quiz_scores WHERE user_id = ? ORDER BY played_at DESC LIMIT 10",
        session["user_id"]
    )

    progress = round((len(visited) / total_sites) * 100, 1) if total_sites > 0 else 0

    return render_template(
        "profile.html",
        user=user,
        visited=visited,
        wishlist=wishlist,
        total_sites=total_sites,
        progress=progress,
        quiz_history=quiz_history
    )


@app.route("/quiz")
def quiz():
    """Render geographic quiz page with 5 random sites"""
    all_sites = db.execute("SELECT id, name, category, era, municipality, latitude, longitude, description FROM sites")
    sample_size = min(5, len(all_sites))
    questions = random.sample(all_sites, sample_size)
    return render_template("quiz.html", questions=questions)

@app.route("/api/quiz/check", methods=["POST"])
def api_quiz_check():
    """Calculate distance and score for a single quiz guess"""
    data = request.get_json()
    site_id = data.get("site_id")
    guess_lat = float(data.get("lat"))
    guess_lon = float(data.get("lon"))

    rows = db.execute("SELECT * FROM sites WHERE id = ?", site_id)
    if not rows:
        return jsonify({"error": "Site not found"}), 404

    site = rows[0]
    distance_km = round(haversine(guess_lat, guess_lon, site["latitude"], site["longitude"]), 2)

    # Max 1000 points per question; loses 10 points per km of error
    points = max(0, round(1000 - (distance_km * 10)))

    return jsonify({
        "distance_km": distance_km,
        "points": points,
        "actual_lat": site["latitude"],
        "actual_lon": site["longitude"],
        "municipality": site["municipality"]
    })


@app.route("/api/quiz/save", methods=["POST"])
def api_quiz_save():
    """Save final quiz score if user is logged in"""
    if not session.get("user_id"):
        return jsonify({"saved": False})

    data = request.get_json()
    score = int(data.get("score", 0))
    total_questions = int(data.get("total_questions", 5))

    db.execute(
        "INSERT INTO quiz_scores (user_id, score, total_questions) VALUES (?, ?, ?)",
        session["user_id"],
        score,
        total_questions
    )

    return jsonify({"saved": True})

@app.route("/register", methods=["GET", "POST"])
def register():
    """Register a new user"""
    session.clear()

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirmation = request.form.get("confirmation", "")

        if not username:
            flash("Enter a username.", "danger")
            return redirect("/register")
        if not password:
            flash("Enter a password.", "danger")
            return redirect("/register")
        if password != confirmation:
            flash("The passwords do not match.", "danger")
            return redirect("/register")

        try:
            user_id = db.execute(
                "INSERT INTO users (username, hash) VALUES (?, ?)",
                username,
                generate_password_hash(password)
            )
        except ValueError:
            flash("Username already exists.", "danger")
            return redirect("/register")

        session["user_id"] = user_id
        flash("Registration completed!", "success")
        return redirect("/")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""
    session.clear()

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash("Enter your username and password", "danger")
            return redirect("/login")

        rows = db.execute("SELECT * FROM users WHERE username = ?", username)
        if len(rows) != 1 or not check_password_hash(rows[0]["hash"], password):
            flash("Invalid username or password", "danger")
            return redirect("/login")

        session["user_id"] = rows[0]["id"]
        flash(f"Welcome back, {username}!", "success")
        return redirect("/")

    return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""
    session.clear()
    return redirect("/")
