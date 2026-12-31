import os
import re
import csv
import io

from datetime import datetime, timezone, timedelta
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
from flask_wtf.csrf import CSRFProtect, generate_csrf, CSRFError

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

app.config["WTF_CSRF_ENABLED"] = True
app.config["WTF_CSRF_TIME_LIMIT"] = 3600

app.config["WTF_CSRF_HEADERS"] = [
    "X-CSRFToken",
    "X-CSRF-Token"
]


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

csrf = CSRFProtect(app)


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

    failed_login_attempts = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    locked_until = db.Column(
        db.DateTime(timezone=True),
        nullable=True,
        default=None
    )

    last_failed_login_at = db.Column(
    db.DateTime(timezone=True),
    nullable=True,
    default=None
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

class LoginAttempt(db.Model):

    __tablename__ = "login_attempts"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    attempted_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    
# ==================================================
# TICKET MODEL - DAY 9
# ==================================================

class Ticket(db.Model):

    __tablename__ = "tickets"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    subject = db.Column(
        db.String(150),
        nullable=False
    )

    category = db.Column(
        db.String(50),
        nullable=False
    )

    message = db.Column(
        db.Text,
        nullable=False
    )

    status = db.Column(
        db.String(30),
        nullable=False,
        default="Open",
        index=True
    )

    admin_reply = db.Column(
        db.Text,
        nullable=True
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    resolved_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True,
        default=None
    )

    user = db.relationship(
        "User",
        backref=db.backref("tickets", lazy=True)
    )

# ==================================================
# NOTIFICATION MODEL - DAY 10
# ==================================================

class Notification(db.Model):

    __tablename__ = "notifications"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    ticket_id = db.Column(
        db.Integer,
        db.ForeignKey("tickets.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    message = db.Column(
        db.String(255),
        nullable=False
    )

    is_read = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
        index=True
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        index=True
    )

    user = db.relationship(
        "User",
        backref=db.backref(
            "notifications",
            lazy=True,
            cascade="all, delete-orphan"
        )
    )

    ticket = db.relationship(
        "Ticket",
        backref=db.backref(
            "notifications",
            lazy=True,
            cascade="all, delete-orphan"
        )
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
# AUDIT LOG MODEL
# ==================================================

class AuditLog(db.Model):

    __tablename__ = "audit_logs"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    actor_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True
    )

    actor_email = db.Column(
        db.String(120),
        nullable=True
    )

    action = db.Column(
        db.String(50),
        nullable=False
    )

    entity_type = db.Column(
        db.String(50),
        nullable=False
    )

    entity_id = db.Column(
        db.Integer,
        nullable=True
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        index=True
    )

    actor = db.relationship(
        "User",
        backref=db.backref("audit_logs", lazy=True)
    )

    def to_dict(self):

        return {
            "id": self.id,
            "actor_id": self.actor_id,
            "actor_email": self.actor_email,
            "action": self.action,
            "entity_type": self.entity_type,
            "entity_id": self.entity_id,
            "description": self.description,
            "created_at": (
                self.created_at.isoformat()
                if self.created_at else None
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

    current_user = getattr(g, "current_user", None)

    unread_notification_count = 0

    if current_user:
        unread_notification_count = Notification.query.filter_by(
            user_id=current_user.id,
            is_read=False
        ).count()

    return {
        "current_user": current_user,
        "csrf_token": generate_csrf,
        "unread_notification_count": unread_notification_count
    }


# ==================================================
# AUDIT LOG HELPER
# ==================================================

def record_audit(
    action,
    entity_type,
    entity_id=None,
    description=None
):

    user = getattr(g, "current_user", None)

    audit = AuditLog(

        actor_id=user.id if user else None,

        actor_email=user.email if user else None,

        action=action,

        entity_type=entity_type,

        entity_id=entity_id,

        description=description

    )

    db.session.add(audit)


# ==================================================
# LOGIN SECURITY
# ==================================================

MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_MINUTES = 15


def get_utc_now():
    return datetime.now(timezone.utc)


def normalize_datetime(value):

    if value is None:
        return None

    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)

    return value.astimezone(timezone.utc)


def is_account_locked(user):

    if not user:
        return False

    now = get_utc_now()

    if user.locked_until:

        locked_until = normalize_datetime(user.locked_until)

        if now < locked_until:
            return True

        user.failed_login_attempts = 0
        user.locked_until = None
        user.last_failed_login_at = None

        LoginAttempt.query.filter_by(
            user_id=user.id
        ).delete()

        db.session.commit()

    return False


def register_failed_login(user):

    if user is None:
        return

    if is_account_locked(user):
        return

    now = get_utc_now()

    window_start = now - timedelta(minutes=LOCKOUT_MINUTES)

    LoginAttempt.query.filter(
        LoginAttempt.user_id == user.id,
        LoginAttempt.attempted_at < window_start
    ).delete()

    attempt = LoginAttempt(
        user_id=user.id,
        attempted_at=now
    )

    db.session.add(attempt)

    attempts = LoginAttempt.query.filter(
        LoginAttempt.user_id == user.id,
        LoginAttempt.attempted_at >= window_start
    ).count()

    user.failed_login_attempts = attempts
    user.last_failed_login_at = now

    if attempts >= MAX_LOGIN_ATTEMPTS:
        user.locked_until = now + timedelta(minutes=LOCKOUT_MINUTES)

    db.session.commit()


def reset_login_attempts(user):

    user.failed_login_attempts = 0
    user.locked_until = None
    user.last_failed_login_at = None

    LoginAttempt.query.filter_by(
        user_id=user.id
    ).delete()

    db.session.commit()


# ==================================================
# VALIDATION HELPERS
# ==================================================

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

        if user and is_account_locked(user):

            remaining = (
                normalize_datetime(user.locked_until)
                - get_utc_now()
            )

            minutes = max(
                1,
                int(remaining.total_seconds() // 60) + 1
            )

            flash(
                f"Account temporarily locked. Try again in approximately {minutes} minute(s).",
                "error"
            )

            return render_template("login.html")

        if user is None or not user.check_password(password):

            register_failed_login(user)

            flash(
                "Incorrect email or password. Please try again.",
                "error"
            )

            return render_template("login.html")

        reset_login_attempts(user)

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
# ADMIN USER MANAGEMENT
# ==================================================

@app.route("/admin/users")
@login_required
@admin_required
def admin_users():

    users = User.query.order_by(
        User.id.asc()
    ).all()

    return render_template(
        "users.html",
        users=users
    )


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
        db.session.flush()

        record_audit(
            "CREATE",
            "Student",
            student.id,
            f"Created student: {student.name}"
        )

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

        record_audit(
            "UPDATE",
            "Student",
            student.id,
            f"Updated student: {student.name}"
        )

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

    student_name = student.name

    student_id = student.id

    db.session.delete(student)

    record_audit(
        "DELETE",
        "Student",
        student_id,
        f"Deleted student: {student_name}"
    )

    db.session.commit()

    flash(
        "Student deleted successfully!",
        "success"
    )

    return redirect(url_for("index"))


# ==================================================
# DAY 9 - USER TICKET MANAGEMENT
# ==================================================

TICKET_CATEGORIES = [
    "Academic",
    "Technical",
    "Account",
    "Other"
]


@app.route("/tickets/create", methods=["GET", "POST"])
@login_required
def create_ticket():

    if request.method == "POST":

        subject = request.form.get("subject", "").strip()
        category = request.form.get("category", "").strip()
        message = request.form.get("message", "").strip()

        errors = []

        if not subject:
            errors.append("Subject is required.")
        elif len(subject) > 150:
            errors.append("Subject cannot exceed 150 characters.")

        if category not in TICKET_CATEGORIES:
            errors.append("Please select a valid category.")

        if not message:
            errors.append("Message is required.")
        elif len(message) > 5000:
            errors.append("Message cannot exceed 5000 characters.")

        if errors:

            for error in errors:
                flash(error, "error")

            return render_template(
                "create_ticket.html",
                categories=TICKET_CATEGORIES
            )

        ticket = Ticket(
            user_id=g.current_user.id,
            subject=subject,
            category=category,
            message=message,
            status="Open"
        )

        db.session.add(ticket)
        db.session.flush()

        record_audit(
            action="CREATE",
            entity_type="Ticket",
            entity_id=ticket.id,
            description=f"Created support ticket in category: {category}"
        )

        db.session.commit()

        flash("Your support ticket was created successfully.", "success")

        return redirect(url_for("my_tickets"))

    return render_template(
        "create_ticket.html",
        categories=TICKET_CATEGORIES
    )


@app.route("/tickets")
@login_required
def my_tickets():

    page = request.args.get("page", 1, type=int)

    tickets = Ticket.query.filter_by(
        user_id=g.current_user.id
    ).order_by(
        Ticket.created_at.desc()
    ).paginate(
        page=page,
        per_page=10,
        error_out=False
    )

    return render_template(
        "my_tickets.html",
        tickets=tickets
    )


@app.route("/tickets/<int:ticket_id>")
@login_required
def view_ticket(ticket_id):

    # Users can access only their own tickets.
    # Filtering by both ID and user ID prevents ID manipulation.

    ticket = Ticket.query.filter_by(
        id=ticket_id,
        user_id=g.current_user.id
    ).first_or_404()

    return render_template(
        "ticket_detail.html",
        ticket=ticket
    )

@app.route("/admin/tickets")
@login_required
@admin_required
def admin_tickets():
    page = request.args.get("page", 1, type=int)
    status = request.args.get("status", "").strip()
    category = request.args.get("category", "").strip()

    query = Ticket.query

    allowed_statuses = ["Open", "In Progress", "Resolved"]

    if status in allowed_statuses:
        query = query.filter(Ticket.status == status)

    if category in TICKET_CATEGORIES:
        query = query.filter(Ticket.category == category)

    tickets = query.order_by(
        Ticket.created_at.desc()
    ).paginate(
        page=page,
        per_page=10,
        error_out=False
    )

    return render_template(
        "admin_tickets.html",
        tickets=tickets,
        selected_status=status,
        selected_category=category,
        statuses=allowed_statuses,
        categories=TICKET_CATEGORIES
    )


# ==================================================
# ADMIN SUPPORT DASHBOARD
# ==================================================

@app.route("/admin/support-dashboard")
@login_required
@admin_required
def admin_support_dashboard():

    # Ticket counts by status
    open_count = Ticket.query.filter_by(
        status="Open"
    ).count()

    in_progress_count = Ticket.query.filter_by(
        status="In Progress"
    ).count()

    resolved_count = Ticket.query.filter_by(
        status="Resolved"
    ).count()

    # Tickets grouped by category
    category_counts = db.session.query(
        Ticket.category,
        func.count(Ticket.id)
    ).group_by(
        Ticket.category
    ).all()

    # Average resolution time
    resolved_tickets = Ticket.query.filter(
        Ticket.status == "Resolved",
        Ticket.resolved_at.isnot(None)
    ).all()

    resolution_times = []

    for ticket in resolved_tickets:

        if ticket.created_at and ticket.resolved_at:

            duration = (
                ticket.resolved_at - ticket.created_at
            ).total_seconds()

            if duration >= 0:
                resolution_times.append(duration)

    if resolution_times:
        average_resolution_hours = (
            sum(resolution_times) / len(resolution_times) / 3600
        )
    else:
        average_resolution_hours = 0

    # Tickets open for more than 2 days
    cutoff_time = datetime.now(timezone.utc) - timedelta(days=2)

    overdue_tickets = Ticket.query.filter(
        Ticket.status != "Resolved",
        Ticket.created_at < cutoff_time
    ).order_by(
        Ticket.created_at.asc()
    ).all()

    return render_template(
        "admin_support_dashboard.html",
        open_count=open_count,
        in_progress_count=in_progress_count,
        resolved_count=resolved_count,
        category_counts=category_counts,
        average_resolution_hours=round(
            average_resolution_hours, 2
        ),
        overdue_tickets=overdue_tickets
    )


@app.route("/admin/tickets/<int:ticket_id>", methods=["GET", "POST"])
@login_required
@admin_required
def admin_ticket_detail(ticket_id):

    ticket = db.get_or_404(Ticket, ticket_id)

    allowed_statuses = ["Open", "In Progress", "Resolved"]

    if request.method == "POST":

        new_reply = request.form.get("admin_reply", "").strip()
        new_status = request.form.get("status", "").strip()

        if len(new_reply) > 5000:
            flash("Reply cannot exceed 5000 characters.", "error")
            return redirect(
                url_for("admin_ticket_detail", ticket_id=ticket.id)
            )

        if new_status not in allowed_statuses:
            flash("Please select a valid ticket status.", "error")
            return redirect(
                url_for("admin_ticket_detail", ticket_id=ticket.id)
            )

        changed = False
        now = datetime.now(timezone.utc)

        # ADMIN REPLY NOTIFICATION
        if new_reply and new_reply != (ticket.admin_reply or ""):

            ticket.admin_reply = new_reply

            notification = Notification(
                user_id=ticket.user_id,
                ticket_id=ticket.id,
                message=f"Admin replied to your ticket: {ticket.subject}"
            )

            db.session.add(notification)

            record_audit(
                action="REPLY",
                entity_type="Ticket",
                entity_id=ticket.id,
                description="Administrator added or updated a ticket reply"
            )

            changed = True

        # TICKET STATUS UPDATE
        if new_status != ticket.status:

            old_status = ticket.status
            ticket.status = new_status

            # Set or clear resolution timestamp
            if new_status == "Resolved":
                ticket.resolved_at = now
            else:
                ticket.resolved_at = None

            notification = Notification(
                user_id=ticket.user_id,
                ticket_id=ticket.id,
                message=(
                    f"Your ticket '{ticket.subject}' "
                    f"status changed to {new_status}."
                )
            )

            db.session.add(notification)

            record_audit(
                action="STATUS_UPDATE",
                entity_type="Ticket",
                entity_id=ticket.id,
                description=(
                    f"Ticket status changed from "
                    f"{old_status} to {new_status}"
                )
            )

            changed = True

        if changed:

            ticket.updated_at = now

            db.session.commit()

            flash("Ticket updated successfully.", "success")

        else:

            flash("No changes were made.", "info")

        return redirect(
            url_for("admin_ticket_detail", ticket_id=ticket.id)
        )

    return render_template(
        "admin_ticket_detail.html",
        ticket=ticket,
        statuses=allowed_statuses
    )


# ==================================================
# USER NOTIFICATIONS
# ==================================================

@app.route("/notifications", methods=["GET"])
@login_required
def notifications():

    page = request.args.get("page", 1, type=int)

    notifications = Notification.query.filter_by(
        user_id=g.current_user.id
    ).order_by(
        Notification.created_at.desc()
    ).paginate(
        page=page,
        per_page=10,
        error_out=False
    )

    return render_template(
        "notifications.html",
        notifications=notifications
    )


# ==================================================
# MARK SINGLE NOTIFICATION AS READ
# ==================================================

@app.route(
    "/notifications/<int:notification_id>/read",
    methods=["POST"]
)
@login_required
def mark_notification_read(notification_id):

    notification = Notification.query.filter_by(
        id=notification_id,
        user_id=g.current_user.id
    ).first_or_404()

    notification.is_read = True

    db.session.commit()

    flash("Notification marked as read.", "success")

    return redirect(url_for("notifications"))


# ==================================================
# MARK ALL NOTIFICATIONS AS READ
# ==================================================

@app.route("/notifications/read-all", methods=["POST"])
@login_required
def mark_all_notifications_read():

    Notification.query.filter_by(
        user_id=g.current_user.id,
        is_read=False
    ).update(
        {"is_read": True},
        synchronize_session=False
    )

    db.session.commit()

    flash("All notifications marked as read.", "success")

    return redirect(url_for("notifications"))


# ==================================================
# STUDENT APIs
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
# CREATE STUDENT API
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
        "email": str(data.get("email", "")).strip().lower(),
        "college": str(data.get("college", "")).strip(),
        "branch": str(data.get("branch", "")).strip()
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
    db.session.flush()

    record_audit(
        "CREATE",
        "Student",
        student.id,
        f"Created student: {student.name}"
    )

    db.session.commit()

    return jsonify({

        "message": "Student registered successfully.",

        "student": student.to_dict()

    }), 201


# ==================================================
# UPDATE STUDENT API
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
        "email": str(data.get("email", "")).strip().lower(),
        "college": str(data.get("college", "")).strip(),
        "branch": str(data.get("branch", "")).strip()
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

    record_audit(
        "UPDATE",
        "Student",
        student.id,
        f"Updated student: {student.name}"
    )

    db.session.commit()

    return jsonify({

        "message": "Student updated successfully.",

        "student": student.to_dict()

    }), 200


# ==================================================
# DELETE STUDENT API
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

    student_name = student.name

    db.session.delete(student)

    record_audit(
        "DELETE",
        "Student",
        id,
        f"Deleted student: {student_name}"
    )

    db.session.commit()

    return "", 204


# ==================================================
# STUDENT CSV EXPORT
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

        writer.writerow([
            sanitize_csv_value(value)
            for value in row
        ])

    record_audit(
        "EXPORT",
        "Student",
        None,
        f"Exported {len(students)} students to CSV"
    )

    db.session.commit()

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
# COURSE APIs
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
# CREATE COURSE API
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
    db.session.flush()

    record_audit(
        "CREATE",
        "Course",
        course.id,
        f"Created course: {course.name}"
    )

    db.session.commit()

    return jsonify({

        "message": "Course created successfully.",

        "course": course.to_dict()

    }), 201


# ==================================================
# UPDATE COURSE API
# ==================================================

@app.route("/api/courses/<int:course_id>", methods=["PUT"])
@login_required
@admin_required
def update_course(course_id):

    course = db.session.get(Course, course_id)

    if course is None:

        return json_error(
            "Course not found.",
            404
        )

    data, error_response = get_json_object()

    if error_response:
        return error_response

    name = str(data.get("name", "")).strip()

    if not name:

        return json_error(
            "Course name is required.",
            400
        )

    duplicate = Course.query.filter(
        func.lower(Course.name) == name.lower(),
        Course.id != course_id
    ).first()

    if duplicate:

        return json_error(
            "Course already exists.",
            409
        )

    course.name = name

    course.description = (
        str(data.get("description", "")).strip() or None
    )

    course.instructor = (
        str(data.get("instructor", "")).strip() or None
    )

    course.duration = (
        str(data.get("duration", "")).strip() or None
    )

    record_audit(
        "UPDATE",
        "Course",
        course.id,
        f"Updated course: {course.name}"
    )

    db.session.commit()

    return jsonify({

        "message": "Course updated successfully.",

        "course": course.to_dict()

    }), 200


# ==================================================
# DELETE COURSE API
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

    course_name = course.name

    db.session.delete(course)

    record_audit(
        "DELETE",
        "Course",
        course_id,
        f"Deleted course: {course_name}"
    )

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

        db.session.flush()

        record_audit(
            "CREATE",
            "Enrolment",
            enrolment.id,
            f"Enrolled student {student.name} in {course.name}"
        )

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


# ==================================================
# UPDATE ENROLMENT API
# ==================================================

@app.route(
    "/api/enrolments/<int:enrolment_id>",
    methods=["PUT"]
)
@login_required
@admin_required
def update_enrolment(enrolment_id):

    enrolment = db.session.get(
        Enrolment,
        enrolment_id
    )

    if enrolment is None:

        return json_error(
            "Enrolment not found.",
            404
        )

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

    student = db.session.get(Student, student_id)

    course = db.session.get(Course, course_id)

    if student is None or course is None:

        return json_error(
            "Student or course not found.",
            404
        )

    duplicate = Enrolment.query.filter(
        Enrolment.student_id == student_id,
        Enrolment.course_id == course_id,
        Enrolment.id != enrolment_id
    ).first()

    if duplicate:

        return json_error(
            "This enrolment already exists.",
            409
        )

    enrolment.student_id = student_id

    enrolment.course_id = course_id

    record_audit(
        "UPDATE",
        "Enrolment",
        enrolment.id,
        f"Updated enrolment {enrolment.id}"
    )

    db.session.commit()

    return jsonify({

        "message": "Enrolment updated successfully.",

        "enrolment": enrolment.to_dict()

    }), 200


# ==================================================
# DELETE ENROLMENT API
# ==================================================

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

    enrolment_id = enrolment.id

    db.session.delete(enrolment)

    record_audit(
        "DELETE",
        "Enrolment",
        enrolment_id,
        f"Deleted enrolment: {enrolment_id}"
    )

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
# ADMIN AUDIT LOG API
# ==================================================

@app.route("/api/audit-logs", methods=["GET"])
@login_required
@admin_required
def get_audit_logs():

    page, per_page, error = get_pagination_parameters()

    if error:
        return error

    action = request.args.get(
        "action",
        ""
    ).strip().upper()

    entity_type = request.args.get(
        "entity_type",
        ""
    ).strip()

    query = AuditLog.query

    if action:

        query = query.filter(
            AuditLog.action == action
        )

    if entity_type:

        query = query.filter(
            func.lower(AuditLog.entity_type)
            == entity_type.lower()
        )

    pagination = query.order_by(
        AuditLog.created_at.desc(),
        AuditLog.id.desc()
    ).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    return jsonify({

        "items": [
            item.to_dict()
            for item in pagination.items
        ],

        "page": pagination.page,

        "per_page": pagination.per_page,

        "total": pagination.total,

        "pages": pagination.pages,

        "has_next": pagination.has_next,

        "has_prev": pagination.has_prev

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

    if request.path.startswith("/api/"):

        return json_error(
            "Forbidden. Administrator privileges required.",
            403
        )

    return error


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
# CSRF ERROR HANDLER
# ==================================================

@app.errorhandler(CSRFError)
def handle_csrf_error(error):
    if request.path.startswith("/api/"):
        return jsonify({
            "error": "CSRF token missing or invalid."
        }), 400

    flash(
        "Your session expired or the security token is invalid. Please try again.",
        "error"
    )

    return redirect(request.referrer or url_for("index"))

    if "CSRF" in str(error).upper():

        if request.path.startswith("/api/"):

            return jsonify({
                "error": "CSRF token missing or invalid."
            }), 400

        flash(
            "Your session expired or the security token is invalid. Please try again.",
            "error"
        )

        return redirect(request.referrer or url_for("index"))

    if request.path.startswith("/api/"):

        return json_error(
            "Bad request.",
            400
        )

    return error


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