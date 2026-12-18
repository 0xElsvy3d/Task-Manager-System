"""
Task Management System - the whole server in ONE file.

How it works (very short):
  * The browser asks for a page (for example /login).
  * A function below (called a "route") runs, talks to the database,
    and sends back an HTML page from the "templates" folder.
  * The database is a single file called tasks.db (SQLite). It is created automatically.

Simplifications (allowed by the project owner): no "remember me", no email check,
no CSRF protection. The SRS requirements are all still kept.
"""
import sqlite3
from datetime import datetime, date
from flask import (Flask, render_template, request, redirect,
                   url_for, session, flash, g)
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "change-this-to-any-text"   # needed so the login session works
DATABASE = "tasks.db"                         # the database file

PRIORITIES = ["Low", "Medium", "High"]
STATUSES = ["To Do", "In Progress", "Completed"]


# ---------------------------------------------------------------- database ---
def get_db():
    """Open the database (once per request) and return it."""
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row        # lets us write row["title"]
    return g.db


@app.teardown_appcontext
def close_db(error):
    """Close the database when the request is finished."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def create_tables():
    """Create the tables from schema.sql if they do not exist yet."""
    db = sqlite3.connect(DATABASE)
    with open("schema.sql", encoding="utf-8") as f:
        db.executescript(f.read())
    db.commit()
    db.close()


# ----------------------------------------------------------------- helpers ---
def now():
    """Current date and time as text."""
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def today():
    """Today's date as text, like 2026-12-18."""
    return date.today().strftime("%Y-%m-%d")


def logged_in():
    return "user_id" in session


def is_overdue(task):
    """Overdue = deadline passed AND not completed (BR-6)."""
    return bool(task["deadline"]) and task["deadline"] < today() and task["status"] != "Completed"


def get_my_task(task_id):
    """Get a task ONLY if it belongs to the logged-in user (BR-3).
    Returns None if it does not exist or belongs to someone else."""
    return get_db().execute(
        "SELECT * FROM tasks WHERE task_id = ? AND user_id = ?",
        (task_id, session["user_id"])).fetchone()


def check_task_form(form, is_new):
    """Validate the Add/Edit form. Returns a list of error messages."""
    errors = []
    if not form["title"].strip():
        errors.append("Title is required.")                          # FR-4
    if form["priority"] not in PRIORITIES:
        errors.append("Priority must be Low, Medium or High.")
    if form["status"] not in STATUSES:
        errors.append("Status must be To Do, In Progress or Completed.")
    if is_new and form["deadline"] and form["deadline"] < today():   # FR-9
        errors.append("A new task cannot have a deadline in the past.")
    return errors


@app.context_processor
def add_to_all_pages():
    """Make these available inside every HTML template."""
    return {"is_overdue": is_overdue, "PRIORITIES": PRIORITIES, "STATUSES": STATUSES}


# ----------------------------------------------------------- account pages ---
@app.route("/")
def home():
    return redirect(url_for("dashboard") if logged_in() else url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    """FR-1: create an account."""
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        if not name or not email:
            flash("Name and email are required.", "error")
        elif len(password) < 8:
            flash("Password must be at least 8 characters.", "error")
        else:
            try:
                get_db().execute(
                    "INSERT INTO users (name, email, password, created_at) VALUES (?, ?, ?, ?)",
                    (name, email, generate_password_hash(password), now()))
                get_db().commit()
                flash("Account created. Please log in.", "success")
                return redirect(url_for("login"))
            except sqlite3.IntegrityError:        # the email is UNIQUE in the database
                flash("This email is already registered.", "error")
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    """FR-2: log in with email and password."""
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        user = get_db().execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user and check_password_hash(user["password"], request.form["password"]):
            session["user_id"] = user["user_id"]   # remember the user in the session
            session["name"] = user["name"]
            return redirect(url_for("dashboard"))
        flash("Wrong email or password.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    """FR-3: log out."""
    session.clear()
    flash("You are logged out.", "success")
    return redirect(url_for("login"))


# ------------------------------------------------------------- task pages ---
@app.route("/dashboard")
def dashboard():
    """Main page: summary (FR-11), task list (FR-5), search/filter/sort (FR-12)."""
    if not logged_in():
        return redirect(url_for("login"))
    uid = session["user_id"]
    db = get_db()

    # --- summary numbers (BR-8) ---
    total = db.execute("SELECT COUNT(*) FROM tasks WHERE user_id = ?", (uid,)).fetchone()[0]
    done = db.execute("SELECT COUNT(*) FROM tasks WHERE user_id = ? AND status = 'Completed'",
                      (uid,)).fetchone()[0]
    percent = round(done / total * 100) if total else 0     # 0 when there are no tasks

    # --- build the query from what the user typed in the search/filter/sort boxes ---
    q = request.args.get("q", "").strip()
    status = request.args.get("status", "")
    priority = request.args.get("priority", "")
    sort = request.args.get("sort", "")

    sql = "SELECT * FROM tasks WHERE user_id = ?"
    params = [uid]
    if q:
        sql += " AND title LIKE ?"
        params.append("%" + q + "%")
    if status in STATUSES:
        sql += " AND status = ?"
        params.append(status)
    if priority in PRIORITIES:
        sql += " AND priority = ?"
        params.append(priority)

    if sort == "deadline":      # tasks without a deadline go last
        sql += " ORDER BY deadline IS NULL OR deadline = '', deadline"
    elif sort == "priority":    # High first
        sql += " ORDER BY CASE priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END"
    else:
        sql += " ORDER BY task_id DESC"                      # newest first

    tasks = db.execute(sql, params).fetchall()
    return render_template("dashboard.html", tasks=tasks, total=total, done=done,
                           percent=percent, q=q, status=status, priority=priority, sort=sort)


@app.route("/task/new", methods=["GET", "POST"])
def add_task():
    """FR-4, FR-8, FR-9, FR-10: create a task."""
    if not logged_in():
        return redirect(url_for("login"))
    if request.method == "POST":
        errors = check_task_form(request.form, is_new=True)
        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("task_form.html", task=request.form, is_new=True)
        status = request.form["status"]
        get_db().execute(
            """INSERT INTO tasks (user_id, title, description, priority, deadline,
                                  status, created_at, completed_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (session["user_id"], request.form["title"].strip(), request.form["description"].strip(),
             request.form["priority"], request.form["deadline"] or None, status, now(),
             now() if status == "Completed" else None))
        get_db().commit()
        flash("Task saved successfully.", "success")
        return redirect(url_for("dashboard"))
    # first visit: empty form with the defaults (Medium, To Do)
    return render_template("task_form.html", is_new=True,
                           task={"title": "", "description": "", "priority": "Medium",
                                 "deadline": "", "status": "To Do"})


@app.route("/task/<int:task_id>")
def task_details(task_id):
    """FR-5: show all information about one task."""
    if not logged_in():
        return redirect(url_for("login"))
    task = get_my_task(task_id)
    if task is None:
        flash("Task not found.", "error")
        return redirect(url_for("dashboard"))
    return render_template("task_details.html", task=task)


@app.route("/task/<int:task_id>/edit", methods=["GET", "POST"])
def edit_task(task_id):
    """FR-6: change a task."""
    if not logged_in():
        return redirect(url_for("login"))
    task = get_my_task(task_id)
    if task is None:
        flash("Task not found.", "error")
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        errors = check_task_form(request.form, is_new=False)
        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("task_form.html", task=request.form, is_new=False, task_id=task_id)
        status = request.form["status"]
        # FR-10: save the completion time when the task becomes Completed
        if status == "Completed":
            completed_at = task["completed_at"] or now()
        else:
            completed_at = None
        get_db().execute(
            """UPDATE tasks SET title = ?, description = ?, priority = ?, deadline = ?,
                                status = ?, completed_at = ?
               WHERE task_id = ? AND user_id = ?""",
            (request.form["title"].strip(), request.form["description"].strip(),
             request.form["priority"], request.form["deadline"] or None, status,
             completed_at, task_id, session["user_id"]))
        get_db().commit()
        flash("Task saved successfully.", "success")
        return redirect(url_for("task_details", task_id=task_id))
    return render_template("task_form.html", task=task, is_new=False, task_id=task_id)


@app.route("/task/<int:task_id>/complete", methods=["POST"])
def complete_task(task_id):
    """The 'Mark as Completed' button."""
    if not logged_in():
        return redirect(url_for("login"))
    if get_my_task(task_id):
        get_db().execute(
            "UPDATE tasks SET status = 'Completed', completed_at = ? WHERE task_id = ? AND user_id = ?",
            (now(), task_id, session["user_id"]))
        get_db().commit()
        flash("Task marked as completed.", "success")
    return redirect(url_for("task_details", task_id=task_id))


@app.route("/task/<int:task_id>/delete", methods=["POST"])
def delete_task(task_id):
    """FR-7: delete a task (the 'Are you sure?' question is asked in the browser, see main.js)."""
    if not logged_in():
        return redirect(url_for("login"))
    get_db().execute("DELETE FROM tasks WHERE task_id = ? AND user_id = ?",
                     (task_id, session["user_id"]))
    get_db().commit()
    flash("Task deleted.", "success")
    return redirect(url_for("dashboard"))


# ------------------------------------------------------------------- start ---
if __name__ == "__main__":
    create_tables()
    print("Open this address in your browser:  http://127.0.0.1:5000")
    app.run(debug=True)
