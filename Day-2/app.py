from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import or_
from datetime import datetime, timezone
import re

app = Flask(__name__)

app.config["SECRET_KEY"] = "student-registration-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///students.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# Student Database Model
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    college = db.Column(db.String(150), nullable=False)
    branch = db.Column(db.String(50), nullable=False)
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "college": self.college,
            "branch": self.branch,
            "created_at": self.created_at.isoformat()
        }


# Input Validation
def validate_student(data):
    required = ["name", "email", "college", "branch"]

    for field in required:
        if not str(data.get(field, "")).strip():
            return f"{field.capitalize()} is required."

    email = str(data["email"]).strip()

    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return "Please enter a valid email address."

    return None


# Dashboard - List and Search Students
@app.route("/")
def index():
    search = request.args.get("search", "").strip()

    query = Student.query

    if search:
        query = query.filter(Student.name.ilike(f"%{search}%"))

    students = query.order_by(Student.id.desc()).all()

    return render_template("index.html", students=students, search=search)


# Add Student
@app.route("/add", methods=["GET", "POST"])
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

        existing = Student.query.filter_by(email=data["email"]).first()

        if existing:
            flash("This email is already registered.", "error")
            return render_template("add_student.html")

        student = Student(**data)
        db.session.add(student)
        db.session.commit()

        flash("Student registered successfully!", "success")
        return redirect(url_for("index"))

    return render_template("add_student.html")


# Edit Student
@app.route("/edit/<int:id>", methods=["GET", "POST"])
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
            return render_template("edit_student.html", student=student)

        duplicate = Student.query.filter(
            Student.email == data["email"],
            Student.id != id
        ).first()

        if duplicate:
            flash("Email already belongs to another student.", "error")
            return render_template("edit_student.html", student=student)

        for key, value in data.items():
            setattr(student, key, value)

        db.session.commit()

        flash("Student details updated successfully!", "success")
        return redirect(url_for("index"))

    return render_template("edit_student.html", student=student)


# Delete Student
@app.route("/delete/<int:id>", methods=["POST"])
def delete_student(id):
    student = db.get_or_404(Student, id)

    db.session.delete(student)
    db.session.commit()

    flash("Student deleted successfully!", "success")
    return redirect(url_for("index"))


# REST API - GET All Students
@app.route("/api/students", methods=["GET"])
def get_students():
    students = Student.query.order_by(Student.id.asc()).all()
    return jsonify([student.to_dict() for student in students]), 200


# REST API - POST New Student
@app.route("/api/students", methods=["POST"])
def create_student_api():
    if not request.is_json:
        return jsonify({"error": "Content-Type must be application/json"}), 415

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "A valid JSON object is required."}), 400

    normalized = {
        "name": str(data.get("name", "")).strip(),
        "email": str(data.get("email", "")).strip().lower(),
        "college": str(data.get("college", "")).strip(),
        "branch": str(data.get("branch", "")).strip()
    }

    error = validate_student(normalized)

    if error:
        return jsonify({"error": error}), 400

    if Student.query.filter_by(email=normalized["email"]).first():
        return jsonify({"error": "Email already registered."}), 409

    student = Student(**normalized)

    db.session.add(student)
    db.session.commit()

    return jsonify({
        "message": "Student registered successfully.",
        "student": student.to_dict()
    }), 201


# Create Database Tables and Start Application
with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(debug=True)