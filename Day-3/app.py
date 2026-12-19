import os
import re
from datetime import datetime, timezone
from functools import wraps

from dotenv import load_dotenv
from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, jsonify, session, g
)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

load_dotenv()

app = Flask(__name__)

app.config["SECRET_KEY"] = os.getenv(
    "SECRET_KEY",
    "studenthub-local-development-key"
)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///students.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

db = SQLAlchemy(app)


# ==========================================
# DATABASE MODELS
# ==========================================

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    college = db.Column(db.String(150), nullable=False)
    branch = db.Column(db.String(50), nullable=False)

    created_at = db.Column(
        db.DateTime,
        default=datetime.now,
        nullable=False
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "college": self.college,
            "branch": self.branch,
            "created_at": (
                self.created_at.isoformat()
                if self.created_at else None
            )
        }


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


# ==========================================
# AUTHENTICATION
# ==========================================

@app.before_request
def load_logged_in_user():
    user_id = session.get("user_id")

    g.current_user = (
        db.session.get(User, user_id)
        if user_id else None
    )


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if g.current_user is None:
            flash("Please log in to access that page.", "error")
            return redirect(
                url_for("login", next=request.path)
            )

        return view(*args, **kwargs)

    return wrapped_view


@app.context_processor
def inject_current_user():
    return {
        "current_user": getattr(g, "current_user", None)
    }


# ==========================================
# VALIDATION
# ==========================================

def valid_email(email):
    return bool(
        re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email)
    )


def validate_student(data):
    required = ["name", "email", "college", "branch"]

    for field in required:
        if not str(data.get(field, "")).strip():
            return f"{field.capitalize()} is required."

    if not valid_email(data["email"]):
        return "Please enter a valid email address."

    return None


# ==========================================
# USER REGISTRATION
# ==========================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if g.current_user:
        return redirect(url_for("index"))

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not all([name, email, password, confirm_password]):
            flash("Please complete all fields.", "error")
            return render_template("register.html")

        if not valid_email(email):
            flash("Enter a valid email address.", "error")
            return render_template("register.html")

        if len(password) < 8:
            flash(
                "Password must contain at least 8 characters.",
                "error"
            )
            return render_template("register.html")

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return render_template("register.html")

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash(
                "An account with this email already exists.",
                "error"
            )
            return render_template("register.html")

        user = User(name=name, email=email)
        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        flash(
            "Your account has been created. Please log in.",
            "success"
        )

        return redirect(url_for("login"))

    return render_template("register.html")


# ==========================================
# USER LOGIN
# ==========================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if g.current_user:
        return redirect(url_for("index"))

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user is None or not user.check_password(password):
            flash(
                "Incorrect email or password. Please try again.",
                "error"
            )
            return render_template("login.html")

        session.clear()
        session["user_id"] = user.id

        flash(f"Welcome back, {user.name}!", "success")

        next_url = request.args.get("next")

        if (
            next_url
            and next_url.startswith("/")
            and not next_url.startswith("//")
        ):
            return redirect(next_url)

        return redirect(url_for("index"))

    return render_template("login.html")


# ==========================================
# USER LOGOUT
# ==========================================

@app.route("/logout", methods=["POST"])
@login_required
def logout():

    session.clear()

    flash(
        "You have been logged out successfully.",
        "success"
    )

    return redirect(url_for("login"))


# ==========================================
# DASHBOARD WITH PAGINATION
# ==========================================

@app.route("/")
@login_required
def index():

    search = request.args.get("search", "").strip()

    page = request.args.get("page", 1, type=int)

    query = Student.query

    if search:
        query = query.filter(
            db.or_(
                Student.name.ilike(f"%{search}%"),
                Student.email.ilike(f"%{search}%"),
                Student.college.ilike(f"%{search}%"),
                Student.branch.ilike(f"%{search}%")
            )
        )

    students = query.order_by(
        Student.id.desc()
    ).paginate(
        page=page,
        per_page=10,
        error_out=False
    )

    return render_template(
        "index.html",
        students=students,
        search=search
    )


# ==========================================
# ADD STUDENT
# ==========================================

@app.route("/add", methods=["GET", "POST"])
@login_required
def add_student():

    if request.method == "POST":

        data = {
            "name": request.form.get("name", "").strip(),
            "email": request.form.get("email", "").strip().lower(),
            "college": request.form.get("college", "").strip(),
            "branch": request.form.get("branch", "").strip()
        }

        error = validate_student(data)

        if error:
            flash(error, "error")
            return render_template("add_student.html")

        existing = Student.query.filter_by(
            email=data["email"]
        ).first()

        if existing:
            flash("This email is already registered.", "error")
            return render_template("add_student.html")

        student = Student(**data)

        db.session.add(student)
        db.session.commit()

        flash("Student registered successfully!", "success")

        return redirect(url_for("index"))

    return render_template("add_student.html")


# ==========================================
# EDIT STUDENT
# ==========================================

@app.route("/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_student(id):

    student = db.get_or_404(Student, id)

    if request.method == "POST":

        data = {
            "name": request.form.get("name", "").strip(),
            "email": request.form.get("email", "").strip().lower(),
            "college": request.form.get("college", "").strip(),
            "branch": request.form.get("branch", "").strip()
        }

        error = validate_student(data)

        if error:
            flash(error, "error")
            return render_template(
                "edit_student.html",
                student=student
            )

        duplicate = Student.query.filter(
            Student.email == data["email"],
            Student.id != id
        ).first()

        if duplicate:
            flash(
                "Email already belongs to another student.",
                "error"
            )
            return render_template(
                "edit_student.html",
                student=student
            )

        for key, value in data.items():
            setattr(student, key, value)

        db.session.commit()

        flash("Student details updated successfully!", "success")

        return redirect(url_for("index"))

    return render_template(
        "edit_student.html",
        student=student
    )


# ==========================================
# DELETE STUDENT
# ==========================================

@app.route("/delete/<int:id>", methods=["POST"])
@login_required
def delete_student(id):

    student = db.get_or_404(Student, id)

    db.session.delete(student)
    db.session.commit()

    flash("Student deleted successfully!", "success")

    return redirect(url_for("index"))


# ==========================================
# API - GET STUDENTS
# ==========================================

@app.route("/api/students", methods=["GET"])
def get_students():

    students = Student.query.order_by(
        Student.id.asc()
    ).all()

    return jsonify(
        [student.to_dict() for student in students]
    ), 200


# ==========================================
# API - CREATE STUDENT
# ==========================================

@app.route("/api/students", methods=["POST"])
def create_student_api():

    if g.current_user is None:
        return jsonify({
            "error": "Authentication required. Please log in."
        }), 401

    if not request.is_json:
        return jsonify({
            "error": "Content-Type must be application/json"
        }), 415

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "A valid JSON object is required."
        }), 400

    normalized = {
        "name": str(data.get("name", "")).strip(),
        "email": str(data.get("email", "")).strip().lower(),
        "college": str(data.get("college", "")).strip(),
        "branch": str(data.get("branch", "")).strip()
    }

    error = validate_student(normalized)

    if error:
        return jsonify({"error": error}), 400

    existing = Student.query.filter_by(
        email=normalized["email"]
    ).first()

    if existing:
        return jsonify({
            "error": "Email already registered."
        }), 409

    student = Student(**normalized)

    db.session.add(student)
    db.session.commit()

    return jsonify({
        "message": "Student registered successfully.",
        "student": student.to_dict()
    }), 201


# ==========================================
# CUSTOM 404 PAGE
# ==========================================

@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


# ==========================================
# CREATE DATABASE TABLES
# ==========================================

with app.app_context():
    db.create_all()


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":
    app.run(debug=True)