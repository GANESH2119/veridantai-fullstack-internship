import os
import re
import csv
import io

from datetime import datetime, timezone
from functools import wraps

from dotenv import load_dotenv

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    jsonify,
    session,
    g,
    Response
)

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

from sqlalchemy import UniqueConstraint, func
from sqlalchemy.exc import IntegrityError

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)


# ==================================================
# APPLICATION CONFIGURATION
# ==================================================

load_dotenv()

app = Flask(__name__)

SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:

    if os.getenv("TESTING", "").lower() == "true":
        SECRET_KEY = "testing-secret-key"

    else:
        raise RuntimeError(
            "SECRET_KEY is missing. Configure it in your environment."
        )

app.config["SECRET_KEY"] = SECRET_KEY

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

app.config["SESSION_COOKIE_SECURE"] = (
    os.getenv("FLASK_ENV") == "production"
)


# ==================================================
# DATABASE CONFIGURATION
# ==================================================

def get_database_uri(database_url=None):

    if database_url is None:
        database_url = os.getenv("DATABASE_URL")

    if not database_url:
        return "sqlite:///students.db"

    database_url = database_url.strip()

    if database_url.startswith("postgres://"):

        database_url = database_url.replace(
            "postgres://",
            "postgresql+psycopg://",
            1
        )

    elif database_url.startswith("postgresql://"):

        database_url = database_url.replace(
            "postgresql://",
            "postgresql+psycopg://",
            1
        )

    return database_url


app.config["SQLALCHEMY_DATABASE_URI"] = get_database_uri()

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_pre_ping": True
}

db = SQLAlchemy(app)

migrate = Migrate(app, db)


# ==================================================
# DATABASE MODELS
# ==================================================

class Student(db.Model):

    __tablename__ = "students"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    college = db.Column(
        db.String(150),
        nullable=False
    )

    branch = db.Column(
        db.String(50),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.now,
        nullable=False
    )

    enrolments = db.relationship(
        "Enrolment",
        back_populates="student",
        cascade="all, delete-orphan"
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

    __tablename__ = "users"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    role = db.Column(
        db.String(20),
        nullable=False,
        default="viewer"
    )

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    def set_password(self, password):

        self.password_hash = generate_password_hash(password)

    def check_password(self, password):

        return check_password_hash(
            self.password_hash,
            password
        )


class Course(db.Model):

    __tablename__ = "courses"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(120),
        nullable=False,
        unique=True
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    instructor = db.Column(
        db.String(100),
        nullable=True
    )

    duration = db.Column(
        db.String(50),
        nullable=True
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.now,
        nullable=False
    )

    enrolments = db.relationship(
        "Enrolment",
        back_populates="course",
        cascade="all, delete-orphan"
    )

    def to_dict(self):

        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "instructor": self.instructor,
            "duration": self.duration,
            "created_at": (
                self.created_at.isoformat()
                if self.created_at else None
            ),
            "enrolled_students": len(self.enrolments)
        }


class Enrolment(db.Model):

    __tablename__ = "enrolments"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.id", ondelete="CASCADE"),
        nullable=False
    )

    course_id = db.Column(
        db.Integer,
        db.ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False
    )

    enrolled_at = db.Column(
        db.DateTime,
        default=datetime.now,
        nullable=False
    )

    __table_args__ = (
        UniqueConstraint(
            "student_id",
            "course_id",
            name="unique_student_course"
        ),
    )

    student = db.relationship(
        "Student",
        back_populates="enrolments"
    )

    course = db.relationship(
        "Course",
        back_populates="enrolments"
    )

    def to_dict(self):

        return {
            "id": self.id,
            "student_id": self.student_id,
            "student_name": self.student.name,
            "course_id": self.course_id,
            "course_name": self.course.name,
            "enrolled_at": (
                self.enrolled_at.isoformat()
                if self.enrolled_at else None
            )
        }


# ==================================================
# AUTHENTICATION AND AUTHORIZATION
# ==================================================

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

            if request.path.startswith("/api/"):

                return jsonify({
                    "error": "Authentication required. Please log in."
                }), 401

            flash(
                "Please log in to access that page.",
                "error"
            )

            return redirect(
                url_for("login", next=request.path)
            )

        return view(*args, **kwargs)

    return wrapped_view


def admin_required(view):

    @wraps(view)
    def wrapped_view(*args, **kwargs):

        if g.current_user is None:

            return jsonify({
                "error": "Authentication required. Please log in."
            }), 401

        if g.current_user.role != "admin":

            return jsonify({
                "error": "Forbidden. Administrator privileges required."
            }), 403

        return view(*args, **kwargs)

    return wrapped_view


@app.context_processor
def inject_current_user():

    return {
        "current_user": getattr(g, "current_user", None)
    }


# ==================================================
# VALIDATION HELPERS
# ==================================================

def valid_email(email):

    return bool(
        re.match(
            r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
            email
        )
    )


def validate_student(data):

    required = [
        "name",
        "email",
        "college",
        "branch"
    ]

    for field in required:

        if not str(data.get(field, "")).strip():

            return f"{field.capitalize()} is required."

    if not valid_email(data["email"]):

        return "Please enter a valid email address."

    return None


def json_error(message, status):

    return jsonify({
        "error": message
    }), status


def get_json_object():

    if not request.is_json:

        return None, json_error(
            "Content-Type must be application/json.",
            400
        )

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return None, json_error(
            "A valid JSON object is required.",
            400
        )

    return data, None


def get_pagination_parameters():

    try:

        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", 10))

    except (ValueError, TypeError):

        return None, None, json_error(
            "Page and per_page must be valid integers.",
            400
        )

    if page < 1 or per_page < 1:

        return None, None, json_error(
            "Page and per_page must be greater than 0.",
            400
        )

    per_page = min(per_page, 50)

    return page, per_page, None


# ==================================================
# CSV SECURITY HELPER
# ==================================================

def sanitize_csv_value(value):

    if value is None:
        return ""

    value = str(value)

    if value.startswith(("=", "+", "-", "@")):

        return "'" + value

    return value


# ==================================================
# USER REGISTRATION
# ==================================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if g.current_user:
        return redirect(url_for("index"))

    if request.method == "POST":

        name = request.form.get("name", "").strip()

        email = request.form.get(
            "email",
            ""
        ).strip().lower()

        password = request.form.get("password", "")

        confirm_password = request.form.get(
            "confirm_password",
            ""
        )

        if not all([
            name,
            email,
            password,
            confirm_password
        ]):

            flash(
                "Please complete all fields.",
                "error"
            )

            return render_template("register.html")

        if not valid_email(email):

            flash(
                "Enter a valid email address.",
                "error"
            )

            return render_template("register.html")

        if len(password) < 8:

            flash(
                "Password must contain at least 8 characters.",
                "error"
            )

            return render_template("register.html")

        if password != confirm_password:

            flash(
                "Passwords do not match.",
                "error"
            )

            return render_template("register.html")

        if User.query.filter_by(email=email).first():

            flash(
                "An account with this email already exists.",
                "error"
            )

            return render_template("register.html")

        user = User(
            name=name,
            email=email,
            role="viewer"
        )

        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        flash(
            "Your account has been created. Please log in.",
            "success"
        )

        return redirect(url_for("login"))

    return render_template("register.html")


# ==================================================
# USER LOGIN
# ==================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if g.current_user:
        return redirect(url_for("index"))

    if request.method == "POST":

        email = request.form.get(
            "email",
            ""
        ).strip().lower()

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

        flash(
            f"Welcome back, {user.name}!",
            "success"
        )

        next_url = request.args.get("next")

        if (
            next_url
            and next_url.startswith("/")
            and not next_url.startswith("//")
        ):

            return redirect(next_url)

        return redirect(url_for("index"))

    return render_template("login.html")


# ==================================================
# USER LOGOUT
# ==================================================

@app.route("/logout", methods=["POST"])
@login_required
def logout():

    session.clear()

    flash(
        "You have been logged out successfully.",
        "success"
    )

    return redirect(url_for("login"))


# ==================================================
# MAIN DASHBOARD
# ==================================================

@app.route("/")
@login_required
def index():

    search = request.args.get(
        "search",
        ""
    ).strip()

    page = max(
        request.args.get("page", 1, type=int),
        1
    )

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


# ==================================================
# LIVE STUDENT DIRECTORY
# ==================================================

@app.route("/students/live")
def live_students():

    return render_template("live_students.html")


# ==================================================
# ADD STUDENT
# ==================================================

@app.route("/add", methods=["GET", "POST"])
@login_required
@admin_required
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

        if Student.query.filter_by(email=data["email"]).first():

            flash(
                "This email is already registered.",
                "error"
            )

            return render_template("add_student.html")

        student = Student(**data)

        db.session.add(student)
        db.session.commit()

        flash(
            "Student registered successfully!",
            "success"
        )

        return redirect(url_for("index"))

    return render_template("add_student.html")


# ==================================================
# EDIT STUDENT
# ==================================================

@app.route("/edit/<int:id>", methods=["GET", "POST"])
@login_required
@admin_required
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

        flash(
            "Student details updated successfully!",
            "success"
        )

        return redirect(url_for("index"))

    return render_template(
        "edit_student.html",
        student=student
    )


# ==================================================
# DELETE STUDENT - WEB
# ==================================================

@app.route("/delete/<int:id>", methods=["POST"])
@login_required
@admin_required
def delete_student(id):

    student = db.get_or_404(Student, id)

    db.session.delete(student)
    db.session.commit()

    flash(
        "Student deleted successfully!",
        "success"
    )

    return redirect(url_for("index"))


# ==================================================
# STUDENT APIs - SEARCH, FILTER AND PAGINATION
# ==================================================

@app.route("/api/students", methods=["GET"])
def get_students():

    search = request.args.get(
        "search",
        ""
    ).strip()

    branch = request.args.get(
        "branch",
        ""
    ).strip()

    course_id = request.args.get(
        "course_id",
        ""
    ).strip()

    page, per_page, error = get_pagination_parameters()

    if error:
        return error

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

    if branch:

        query = query.filter(
            Student.branch.ilike(f"%{branch}%")
        )

    if course_id:

        try:

            course_id = int(course_id)

        except ValueError:

            return json_error(
                "Invalid course_id.",
                400
            )

        query = query.join(
            Enrolment,
            Student.id == Enrolment.student_id
        ).filter(
            Enrolment.course_id == course_id
        )

    pagination = query.distinct().order_by(
        Student.id.desc()
    ).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    return jsonify({

        "items": [
            student.to_dict()
            for student in pagination.items
        ],

        "page": pagination.page,
        "per_page": pagination.per_page,
        "total": pagination.total,
        "pages": pagination.pages,

        "has_next": pagination.has_next,
        "has_prev": pagination.has_prev,

        "filters": {
            "search": search,
            "branch": branch,
            "course_id": course_id
        }

    }), 200


@app.route("/api/students/<int:id>", methods=["GET"])
def get_student(id):

    student = db.session.get(Student, id)

    if student is None:

        return json_error(
            "Student not found.",
            404
        )

    return jsonify({
        "student": student.to_dict()
    }), 200


# ==================================================
# CREATE STUDENT API - ADMIN ONLY
# ==================================================

@app.route("/api/students", methods=["POST"])
@login_required
@admin_required
def create_student_api():

    data, error_response = get_json_object()

    if error_response:
        return error_response

    normalized = {

        "name": str(data.get("name", "")).strip(),

        "email": str(
            data.get("email", "")
        ).strip().lower(),

        "college": str(
            data.get("college", "")
        ).strip(),

        "branch": str(
            data.get("branch", "")
        ).strip()
    }

    error = validate_student(normalized)

    if error:
        return json_error(error, 400)

    if Student.query.filter_by(
        email=normalized["email"]
    ).first():

        return json_error(
            "Email already registered.",
            409
        )

    student = Student(**normalized)

    db.session.add(student)
    db.session.commit()

    return jsonify({

        "message": "Student registered successfully.",

        "student": student.to_dict()

    }), 201


# ==================================================
# UPDATE STUDENT API - ADMIN ONLY
# ==================================================

@app.route("/api/students/<int:id>", methods=["PUT"])
@login_required
@admin_required
def update_student_api(id):

    student = db.session.get(Student, id)

    if student is None:

        return json_error(
            "Student not found.",
            404
        )

    data, error_response = get_json_object()

    if error_response:
        return error_response

    normalized = {

        "name": str(data.get("name", "")).strip(),

        "email": str(
            data.get("email", "")
        ).strip().lower(),

        "college": str(
            data.get("college", "")
        ).strip(),

        "branch": str(
            data.get("branch", "")
        ).strip()
    }

    error = validate_student(normalized)

    if error:
        return json_error(error, 400)

    duplicate = Student.query.filter(
        Student.email == normalized["email"],
        Student.id != id
    ).first()

    if duplicate:

        return json_error(
            "A student with this email already exists.",
            409
        )

    for key, value in normalized.items():

        setattr(student, key, value)

    db.session.commit()

    return jsonify({

        "message": "Student updated successfully.",

        "student": student.to_dict()

    }), 200


# ==================================================
# DELETE STUDENT API - ADMIN ONLY
# ==================================================

@app.route("/api/students/<int:id>", methods=["DELETE"])
@login_required
@admin_required
def delete_student_api(id):

    student = db.session.get(Student, id)

    if student is None:

        return json_error(
            "Student not found.",
            404
        )

    db.session.delete(student)
    db.session.commit()

    return "", 204


# ==================================================
# ADMIN-ONLY STUDENT CSV EXPORT
# ==================================================

@app.route("/api/students/export", methods=["GET"])
@login_required
@admin_required
def export_students_csv():

    students = Student.query.order_by(
        Student.id.asc()
    ).all()

    output = io.StringIO()

    writer = csv.writer(output)

    writer.writerow([
        "Student ID",
        "Student Name",
        "Email",
        "College",
        "Branch",
        "Enrolled Courses",
        "Created At"
    ])

    for student in students:

        course_names = [
            enrolment.course.name
            for enrolment in student.enrolments
            if enrolment.course is not None
        ]

        row = [

            student.id,

            student.name,

            student.email,

            student.college,

            student.branch,

            ", ".join(course_names),

            (
                student.created_at.isoformat()
                if student.created_at else ""
            )
        ]

        safe_row = [
            sanitize_csv_value(value)
            for value in row
        ]

        writer.writerow(safe_row)

    csv_content = "\ufeff" + output.getvalue()

    output.close()

    return Response(

        csv_content,

        mimetype="text/csv",

        headers={
            "Content-Disposition":
                "attachment; filename=students_export.csv"
        }
    )


# ==================================================
# COURSE APIs - SEARCH AND PAGINATION
# ==================================================

@app.route("/api/courses", methods=["GET"])
def get_courses():

    search = request.args.get(
        "search",
        ""
    ).strip()

    page, per_page, error = get_pagination_parameters()

    if error:
        return error

    query = Course.query

    if search:

        query = query.filter(
            Course.name.ilike(f"%{search}%")
        )

    pagination = query.order_by(
        Course.id.desc()
    ).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    return jsonify({

        "courses": [
            course.to_dict()
            for course in pagination.items
        ],

        "total": pagination.total,
        "page": pagination.page,
        "per_page": pagination.per_page,
        "pages": pagination.pages,

        "has_next": pagination.has_next,
        "has_prev": pagination.has_prev

    }), 200


# ==================================================
# CREATE COURSE API - ADMIN ONLY
# ==================================================

@app.route("/api/courses", methods=["POST"])
@login_required
@admin_required
def create_course():

    data, error_response = get_json_object()

    if error_response:
        return error_response

    name = str(
        data.get("name", "")
    ).strip()

    if not name:

        return json_error(
            "Course name is required.",
            400
        )

    existing = Course.query.filter(
        func.lower(Course.name) == name.lower()
    ).first()

    if existing:

        return json_error(
            "Course already exists.",
            409
        )

    course = Course(

        name=name,

        description=str(
            data.get("description", "")
        ).strip() or None,

        instructor=str(
            data.get("instructor", "")
        ).strip() or None,

        duration=str(
            data.get("duration", "")
        ).strip() or None
    )

    db.session.add(course)
    db.session.commit()

    return jsonify({

        "message": "Course created successfully.",

        "course": course.to_dict()

    }), 201


# ==================================================
# DELETE COURSE API - ADMIN ONLY
# ==================================================

@app.route("/api/courses/<int:course_id>", methods=["DELETE"])
@login_required
@admin_required
def delete_course(course_id):

    course = db.session.get(Course, course_id)

    if course is None:

        return json_error(
            "Course not found.",
            404
        )

    db.session.delete(course)
    db.session.commit()

    return jsonify({

        "message": "Course deleted successfully."

    }), 200


# ==================================================
# ENROLMENT APIs
# ==================================================

@app.route("/api/enrolments", methods=["POST"])
@login_required
@admin_required
def create_enrolment():

    data, error_response = get_json_object()

    if error_response:
        return error_response

    try:

        student_id = int(data.get("student_id"))

        course_id = int(data.get("course_id"))

    except (ValueError, TypeError):

        return json_error(
            "Valid student_id and course_id are required.",
            400
        )

    student = db.session.get(
        Student,
        student_id
    )

    course = db.session.get(
        Course,
        course_id
    )

    if student is None:

        return json_error(
            "Student not found.",
            404
        )

    if course is None:

        return json_error(
            "Course not found.",
            404
        )

    existing = Enrolment.query.filter_by(

        student_id=student_id,

        course_id=course_id

    ).first()

    if existing:

        return json_error(
            "Student is already enrolled in this course.",
            409
        )

    enrolment = Enrolment(

        student_id=student_id,

        course_id=course_id
    )

    db.session.add(enrolment)

    try:

        db.session.commit()

    except IntegrityError:

        db.session.rollback()

        return json_error(
            "Duplicate enrolment is not allowed.",
            409
        )

    return jsonify({

        "message": "Student enrolled successfully.",

        "enrolment": enrolment.to_dict()

    }), 201


@app.route(
    "/api/enrolments/<int:enrolment_id>",
    methods=["DELETE"]
)
@login_required
@admin_required
def delete_enrolment(enrolment_id):

    enrolment = db.session.get(
        Enrolment,
        enrolment_id
    )

    if enrolment is None:

        return json_error(
            "Enrolment not found.",
            404
        )

    db.session.delete(enrolment)
    db.session.commit()

    return jsonify({

        "message": "Enrolment removed successfully."

    }), 200


# ==================================================
# GET STUDENT COURSES
# ==================================================

@app.route(
    "/api/students/<int:student_id>/courses",
    methods=["GET"]
)
def get_student_courses(student_id):

    student = db.session.get(
        Student,
        student_id
    )

    if student is None:

        return json_error(
            "Student not found.",
            404
        )

    enrolments = Enrolment.query.filter_by(
        student_id=student_id
    ).all()

    return jsonify({

        "student": student.to_dict(),

        "courses": [

            {
                "id": item.course.id,

                "name": item.course.name,

                "description": item.course.description,

                "instructor": item.course.instructor,

                "enrolled_at": item.enrolled_at.isoformat()
            }

            for item in enrolments
        ],

        "total": len(enrolments)

    }), 200


# ==================================================
# DASHBOARD STATISTICS API
# ==================================================

@app.route("/api/dashboard/stats", methods=["GET"])
@login_required
def dashboard_stats():

    total_students = Student.query.count()

    total_courses = Course.query.count()

    total_enrolments = Enrolment.query.count()

    course_statistics = (

        db.session.query(

            Course.id,

            Course.name,

            func.count(
                Enrolment.id
            ).label("enrolment_count")

        )

        .outerjoin(
            Enrolment,
            Course.id == Enrolment.course_id
        )

        .group_by(
            Course.id,
            Course.name
        )

        .order_by(
            Course.name
        )

        .all()
    )

    return jsonify({

        "total_students": total_students,

        "total_courses": total_courses,

        "total_enrolments": total_enrolments,

        "courses": [

            {
                "course_id": item.id,

                "course_name": item.name,

                "enrolments": item.enrolment_count
            }

            for item in course_statistics
        ]

    }), 200


# ==================================================
# ERROR HANDLERS
# ==================================================

@app.errorhandler(400)
def bad_request(error):

    if request.path.startswith("/api/"):

        return json_error(
            "Bad request.",
            400
        )

    return error


@app.errorhandler(401)
def unauthorized(error):

    if request.path.startswith("/api/"):

        return json_error(
            "Authentication required.",
            401
        )

    return error


@app.errorhandler(403)
def forbidden(error):

    return json_error(
        "Forbidden. Administrator privileges required.",
        403
    )


@app.errorhandler(404)
def page_not_found(error):

    if request.path.startswith("/api/"):

        return json_error(
            "Resource not found.",
            404
        )

    return render_template("404.html"), 404


@app.errorhandler(405)
def method_not_allowed(error):

    if request.path.startswith("/api/"):

        return json_error(
            "Method not allowed.",
            405
        )

    return error


@app.errorhandler(500)
def internal_server_error(error):

    db.session.rollback()

    if request.path.startswith("/api/"):

        return json_error(
            "Internal server error.",
            500
        )

    return "Internal Server Error", 500


# ==================================================
# RUN APPLICATION
# ==================================================

if __name__ == "__main__":

    app.run(

        debug=os.getenv(
            "FLASK_DEBUG",
            "false"
        ).lower() == "true"

    )