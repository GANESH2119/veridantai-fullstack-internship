
import csv
import io

import pytest

from flask_wtf.csrf import CSRFError

from app import (
    app,
    db,
    User,
    Student,
    Course,
    Enrolment,
    Ticket,
    Notification,
    LoginAttempt,
    AuditLog,
    csrf,
    get_database_uri
)


# ==================================================
# TEST CLIENT FIXTURE
# ==================================================

@pytest.fixture
def client():

    app.config.update({
        "TESTING": True,
        "SECRET_KEY": "test-secret-key",
        "WTF_CSRF_ENABLED": False
    })

    with app.app_context():

        db.session.remove()
        db.drop_all()
        db.create_all()

        test_client = app.test_client()

        yield test_client

        db.session.remove()
        db.drop_all()


# ==================================================
# ADMIN CLIENT FIXTURE
# ==================================================

@pytest.fixture
def authenticated_client(client):

    with app.app_context():

        user = User(
            name="Test Admin",
            email="test@example.com",
            role="admin"
        )

        user.set_password("TestPassword123")

        db.session.add(user)
        db.session.commit()

        user_id = user.id

    with client.session_transaction() as session:
        session["user_id"] = user_id

    return client


# ==================================================
# VIEWER CLIENT FIXTURE
# ==================================================

@pytest.fixture
def viewer_client(client):

    with app.app_context():

        user = User(
            name="Viewer User",
            email="viewer@example.com",
            role="viewer"
        )

        user.set_password("ViewerPassword123")

        db.session.add(user)
        db.session.commit()

        user_id = user.id

    with client.session_transaction() as session:
        session["user_id"] = user_id

    return client


# ==================================================
# TEST DATA HELPERS
# ==================================================

def valid_student_data():

    return {
        "name": "Rahul Kumar",
        "email": "rahul@example.com",
        "college": "ABC Engineering College",
        "branch": "CSE"
    }


def valid_course_data():

    return {
        "name": "Python Programming",
        "description": "Complete Python course",
        "instructor": "John",
        "duration": "3 Months"
    }


def create_test_student():

    student = Student(**valid_student_data())

    db.session.add(student)
    db.session.commit()

    return student.id


def create_test_course():

    course = Course(**valid_course_data())

    db.session.add(course)
    db.session.commit()

    return course.id


# ==================================================
# DAY 5 - STUDENT API TESTS
# ==================================================

def test_get_students_api(client):

    response = client.get("/api/students")

    assert response.status_code == 200

    data = response.get_json()

    assert "items" in data
    assert "page" in data
    assert "total" in data
    assert "pages" in data

    assert data["items"] == []
    assert data["page"] == 1
    assert data["total"] == 0
    assert data["pages"] == 0


def test_create_student_api_success(authenticated_client):

    response = authenticated_client.post(
        "/api/students",
        json=valid_student_data()
    )

    assert response.status_code == 201

    data = response.get_json()

    assert "student" in data
    assert data["student"]["name"] == "Rahul Kumar"


def test_create_student_invalid_email(authenticated_client):

    data = valid_student_data()
    data["email"] = "invalid-email"

    response = authenticated_client.post(
        "/api/students",
        json=data
    )

    assert response.status_code == 400


def test_create_student_without_login(client):

    response = client.post(
        "/api/students",
        json=valid_student_data()
    )

    assert response.status_code == 401


def test_get_student_by_id(client):

    with app.app_context():
        student_id = create_test_student()

    response = client.get(
        f"/api/students/{student_id}"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["student"]["name"] == "Rahul Kumar"


def test_get_student_not_found(client):

    response = client.get("/api/students/9999")

    assert response.status_code == 404


def test_update_student_success(authenticated_client):

    with app.app_context():
        student_id = create_test_student()

    updated_data = {
        "name": "Rahul Updated",
        "email": "rahulupdated@example.com",
        "college": "XYZ Engineering College",
        "branch": "AI&DS"
    }

    response = authenticated_client.put(
        f"/api/students/{student_id}",
        json=updated_data
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["student"]["name"] == "Rahul Updated"


def test_update_student_invalid_data(authenticated_client):

    with app.app_context():
        student_id = create_test_student()

    invalid_data = valid_student_data()
    invalid_data["email"] = "wrong-email"

    response = authenticated_client.put(
        f"/api/students/{student_id}",
        json=invalid_data
    )

    assert response.status_code == 400


def test_update_student_not_found(authenticated_client):

    response = authenticated_client.put(
        "/api/students/9999",
        json=valid_student_data()
    )

    assert response.status_code == 404


def test_update_student_without_login(client):

    response = client.put(
        "/api/students/1",
        json=valid_student_data()
    )

    assert response.status_code == 401


def test_delete_student_success(authenticated_client):

    with app.app_context():
        student_id = create_test_student()

    response = authenticated_client.delete(
        f"/api/students/{student_id}"
    )

    assert response.status_code == 204
    assert response.data == b""

    with app.app_context():

        student = db.session.get(Student, student_id)

        assert student is None


def test_delete_student_not_found(authenticated_client):

    response = authenticated_client.delete(
        "/api/students/9999"
    )

    assert response.status_code == 404


def test_delete_student_without_login(client):

    response = client.delete("/api/students/1")

    assert response.status_code == 401


def test_database_url_is_used_when_set(monkeypatch):

    test_url = (
        "postgresql://test_user:test_password"
        "@localhost:5432/test_database"
    )

    monkeypatch.setenv("DATABASE_URL", test_url)

    database_uri = get_database_uri()

    assert database_uri == (
        "postgresql+psycopg://test_user:test_password"
        "@localhost:5432/test_database"
    )


def test_sqlite_fallback_when_database_url_missing(monkeypatch):

    monkeypatch.delenv("DATABASE_URL", raising=False)

    database_uri = get_database_uri()

    assert database_uri == "sqlite:///students.db"


def test_live_students_page_returns_200(client):

    response = client.get("/students/live")

    assert response.status_code == 200

    assert b"Live Student Directory" in response.data


def test_students_api_search_and_pagination(client):

    with app.app_context():

        student = Student(**valid_student_data())

        db.session.add(student)
        db.session.commit()

    response = client.get(
        "/api/students?search=Rahul&page=1"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert len(data["items"]) == 1
    assert data["items"][0]["name"] == "Rahul Kumar"
    assert data["page"] == 1
    assert data["total"] == 1


def test_students_api_invalid_page(client):

    response = client.get(
        "/api/students?page=0"
    )

    assert response.status_code == 400


def test_create_student_duplicate_email(authenticated_client):

    first_response = authenticated_client.post(
        "/api/students",
        json=valid_student_data()
    )

    assert first_response.status_code == 201

    second_response = authenticated_client.post(
        "/api/students",
        json=valid_student_data()
    )

    assert second_response.status_code == 409


def test_login_page_loads(client):

    response = client.get("/login")

    assert response.status_code == 200


def test_register_page_loads(client):

    response = client.get("/register")

    assert response.status_code == 200


# ==================================================
# DAY 6 - COURSE API TESTS
# ==================================================

def test_get_courses_api(client):

    response = client.get("/api/courses")

    assert response.status_code == 200

    data = response.get_json()

    assert data["courses"] == []
    assert data["total"] == 0


def test_create_course_success(authenticated_client):

    response = authenticated_client.post(
        "/api/courses",
        json=valid_course_data()
    )

    assert response.status_code == 201

    data = response.get_json()

    assert data["course"]["name"] == "Python Programming"


def test_create_course_without_login(client):

    response = client.post(
        "/api/courses",
        json=valid_course_data()
    )

    assert response.status_code == 401


def test_create_course_duplicate(authenticated_client):

    first_response = authenticated_client.post(
        "/api/courses",
        json=valid_course_data()
    )

    assert first_response.status_code == 201

    duplicate_data = valid_course_data()
    duplicate_data["name"] = "python programming"

    second_response = authenticated_client.post(
        "/api/courses",
        json=duplicate_data
    )

    assert second_response.status_code == 409


def test_create_course_without_name(authenticated_client):

    response = authenticated_client.post(
        "/api/courses",
        json={"description": "Test course"}
    )

    assert response.status_code == 400


def test_delete_course_success(authenticated_client):

    with app.app_context():
        course_id = create_test_course()

    response = authenticated_client.delete(
        f"/api/courses/{course_id}"
    )

    assert response.status_code == 200

    with app.app_context():

        course = db.session.get(Course, course_id)

        assert course is None


def test_delete_course_not_found(authenticated_client):

    response = authenticated_client.delete(
        "/api/courses/9999"
    )

    assert response.status_code == 404


# ==================================================
# DAY 6 - ENROLMENT API TESTS
# ==================================================

def test_create_enrolment_success(authenticated_client):

    with app.app_context():

        student_id = create_test_student()
        course_id = create_test_course()

    response = authenticated_client.post(
        "/api/enrolments",
        json={
            "student_id": student_id,
            "course_id": course_id
        }
    )

    assert response.status_code == 201

    data = response.get_json()

    assert data["enrolment"]["student_id"] == student_id
    assert data["enrolment"]["course_id"] == course_id


def test_create_enrolment_without_login(client):

    response = client.post(
        "/api/enrolments",
        json={
            "student_id": 1,
            "course_id": 1
        }
    )

    assert response.status_code == 401


def test_duplicate_enrolment_not_allowed(authenticated_client):

    with app.app_context():

        student_id = create_test_student()
        course_id = create_test_course()

    enrolment_data = {
        "student_id": student_id,
        "course_id": course_id
    }

    first_response = authenticated_client.post(
        "/api/enrolments",
        json=enrolment_data
    )

    assert first_response.status_code == 201

    second_response = authenticated_client.post(
        "/api/enrolments",
        json=enrolment_data
    )

    assert second_response.status_code == 409


def test_enrolment_student_not_found(authenticated_client):

    with app.app_context():
        course_id = create_test_course()

    response = authenticated_client.post(
        "/api/enrolments",
        json={
            "student_id": 9999,
            "course_id": course_id
        }
    )

    assert response.status_code == 404


def test_enrolment_course_not_found(authenticated_client):

    with app.app_context():
        student_id = create_test_student()

    response = authenticated_client.post(
        "/api/enrolments",
        json={
            "student_id": student_id,
            "course_id": 9999
        }
    )

    assert response.status_code == 404


def test_get_student_courses(client):

    with app.app_context():

        student_id = create_test_student()
        course_id = create_test_course()

        enrolment = Enrolment(
            student_id=student_id,
            course_id=course_id
        )

        db.session.add(enrolment)
        db.session.commit()

    response = client.get(
        f"/api/students/{student_id}/courses"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["student"]["id"] == student_id
    assert data["total"] == 1
    assert data["courses"][0]["name"] == "Python Programming"


def test_get_student_courses_not_found(client):

    response = client.get(
        "/api/students/9999/courses"
    )

    assert response.status_code == 404


def test_delete_enrolment_success(authenticated_client):

    with app.app_context():

        student_id = create_test_student()
        course_id = create_test_course()

        enrolment = Enrolment(
            student_id=student_id,
            course_id=course_id
        )

        db.session.add(enrolment)
        db.session.commit()

        enrolment_id = enrolment.id

    response = authenticated_client.delete(
        f"/api/enrolments/{enrolment_id}"
    )

    assert response.status_code == 200

    with app.app_context():

        enrolment = db.session.get(Enrolment, enrolment_id)

        assert enrolment is None


def test_delete_enrolment_not_found(authenticated_client):

    response = authenticated_client.delete(
        "/api/enrolments/9999"
    )

    assert response.status_code == 404


# ==================================================
# DAY 6 - DASHBOARD STATISTICS TESTS
# ==================================================

def test_dashboard_stats_success(authenticated_client):

    with app.app_context():

        student_id = create_test_student()
        course_id = create_test_course()

        enrolment = Enrolment(
            student_id=student_id,
            course_id=course_id
        )

        db.session.add(enrolment)
        db.session.commit()

    response = authenticated_client.get(
        "/api/dashboard/stats"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["total_students"] == 1
    assert data["total_courses"] == 1
    assert data["total_enrolments"] == 1

    assert data["courses"][0]["course_name"] == "Python Programming"
    assert data["courses"][0]["enrolments"] == 1


def test_dashboard_stats_without_login(client):

    response = client.get("/api/dashboard/stats")

    assert response.status_code == 401


# ==================================================
# DAY 6 - API VALIDATION TESTS
# ==================================================

def test_create_course_invalid_json(authenticated_client):

    response = authenticated_client.post(
        "/api/courses",
        data="invalid json",
        content_type="application/json"
    )

    assert response.status_code == 400


def test_create_enrolment_invalid_ids(authenticated_client):

    response = authenticated_client.post(
        "/api/enrolments",
        json={
            "student_id": "invalid",
            "course_id": "invalid"
        }
    )

    assert response.status_code == 400


# ==================================================
# DAY 7 - USER ROLE TESTS
# ==================================================

def test_new_user_default_role_is_viewer(client):

    with app.app_context():

        user = User(
            name="New User",
            email="newuser@example.com"
        )

        user.set_password("Password123")

        db.session.add(user)
        db.session.commit()

        assert user.role == "viewer"


def test_registration_creates_viewer_user(client):

    response = client.post(
        "/register",
        data={
            "name": "New Viewer",
            "email": "newviewer@example.com",
            "password": "Password123",
            "confirm_password": "Password123"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    with app.app_context():

        user = User.query.filter_by(
            email="newviewer@example.com"
        ).first()

        assert user is not None
        assert user.role == "viewer"


def test_viewer_cannot_create_student(viewer_client):

    response = viewer_client.post(
        "/api/students",
        json=valid_student_data()
    )

    assert response.status_code == 403


def test_viewer_cannot_update_student(viewer_client):

    with app.app_context():
        student_id = create_test_student()

    response = viewer_client.put(
        f"/api/students/{student_id}",
        json=valid_student_data()
    )

    assert response.status_code == 403


def test_viewer_cannot_delete_student(viewer_client):

    with app.app_context():
        student_id = create_test_student()

    response = viewer_client.delete(
        f"/api/students/{student_id}"
    )

    assert response.status_code == 403


def test_viewer_cannot_create_course(viewer_client):

    response = viewer_client.post(
        "/api/courses",
        json=valid_course_data()
    )

    assert response.status_code == 403


def test_viewer_cannot_delete_course(viewer_client):

    with app.app_context():
        course_id = create_test_course()

    response = viewer_client.delete(
        f"/api/courses/{course_id}"
    )

    assert response.status_code == 403


def test_viewer_cannot_create_enrolment(viewer_client):

    with app.app_context():

        student_id = create_test_student()
        course_id = create_test_course()

    response = viewer_client.post(
        "/api/enrolments",
        json={
            "student_id": student_id,
            "course_id": course_id
        }
    )

    assert response.status_code == 403


def test_viewer_cannot_delete_enrolment(viewer_client):

    with app.app_context():

        student_id = create_test_student()
        course_id = create_test_course()

        enrolment = Enrolment(
            student_id=student_id,
            course_id=course_id
        )

        db.session.add(enrolment)
        db.session.commit()

        enrolment_id = enrolment.id

    response = viewer_client.delete(
        f"/api/enrolments/{enrolment_id}"
    )

    assert response.status_code == 403


def test_viewer_can_read_students(viewer_client):

    with app.app_context():
        create_test_student()

    response = viewer_client.get("/api/students")

    assert response.status_code == 200


def test_viewer_can_read_courses(viewer_client):

    with app.app_context():
        create_test_course()

    response = viewer_client.get("/api/courses")

    assert response.status_code == 200


# ==================================================
# DAY 7 - STUDENT FILTER TESTS
# ==================================================

def test_students_filter_by_branch(client):

    with app.app_context():

        student1 = Student(
            name="Rahul Kumar",
            email="rahul@example.com",
            college="ABC College",
            branch="CSE"
        )

        student2 = Student(
            name="Priya Sharma",
            email="priya@example.com",
            college="XYZ College",
            branch="ECE"
        )

        db.session.add_all([student1, student2])
        db.session.commit()

    response = client.get(
        "/api/students?branch=CSE"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["total"] == 1
    assert data["items"][0]["branch"] == "CSE"


def test_students_filter_by_course(client):

    with app.app_context():

        student_id = create_test_student()
        course_id = create_test_course()

        enrolment = Enrolment(
            student_id=student_id,
            course_id=course_id
        )

        db.session.add(enrolment)
        db.session.commit()

    response = client.get(
        f"/api/students?course_id={course_id}"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["total"] == 1
    assert data["items"][0]["id"] == student_id


def test_students_filter_invalid_course_id(client):

    response = client.get(
        "/api/students?course_id=invalid"
    )

    assert response.status_code == 400


def test_students_filter_combined_search_and_branch(client):

    with app.app_context():

        student1 = Student(
            name="Rahul Kumar",
            email="rahul@example.com",
            college="ABC College",
            branch="CSE"
        )

        student2 = Student(
            name="Rahul Sharma",
            email="rahul2@example.com",
            college="XYZ College",
            branch="ECE"
        )

        db.session.add_all([student1, student2])
        db.session.commit()

    response = client.get(
        "/api/students?search=Rahul&branch=CSE"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["total"] == 1
    assert data["items"][0]["branch"] == "CSE"


# ==================================================
# DAY 7 - COURSE SEARCH AND PAGINATION TESTS
# ==================================================

def test_course_search_by_name(client):

    with app.app_context():

        course1 = Course(name="Python Programming")
        course2 = Course(name="Java Programming")
        course3 = Course(name="Machine Learning")

        db.session.add_all([
            course1,
            course2,
            course3
        ])

        db.session.commit()

    response = client.get(
        "/api/courses?search=Python"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["total"] == 1
    assert data["courses"][0]["name"] == "Python Programming"


def test_course_search_no_results(client):

    with app.app_context():
        create_test_course()

    response = client.get(
        "/api/courses?search=NonExistingCourse"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["total"] == 0
    assert data["courses"] == []


def test_course_pagination(client):

    with app.app_context():

        courses = [

            Course(name=f"Course {number}")

            for number in range(1, 13)
        ]

        db.session.add_all(courses)
        db.session.commit()

    response = client.get(
        "/api/courses?page=1&per_page=5"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert len(data["courses"]) == 5
    assert data["total"] == 12
    assert data["page"] == 1
    assert data["pages"] == 3
    assert data["has_next"] is True


def test_course_pagination_invalid_page(client):

    response = client.get(
        "/api/courses?page=0"
    )

    assert response.status_code == 400


# ==================================================
# DAY 7 - CSV EXPORT TESTS
# ==================================================

def test_admin_can_export_students_csv(authenticated_client):

    with app.app_context():
        create_test_student()

    response = authenticated_client.get(
        "/api/students/export"
    )

    assert response.status_code == 200

    assert "text/csv" in response.content_type

    assert "attachment" in response.headers.get(
        "Content-Disposition",
        ""
    )

    assert "students_export.csv" in response.headers.get(
        "Content-Disposition",
        ""
    )


def test_viewer_cannot_export_students_csv(viewer_client):

    response = viewer_client.get(
        "/api/students/export"
    )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_export_csv(client):

    response = client.get(
        "/api/students/export"
    )

    assert response.status_code == 401


def test_csv_export_contains_student_and_course_data(
    authenticated_client
):

    with app.app_context():

        student_id = create_test_student()
        course_id = create_test_course()

        enrolment = Enrolment(
            student_id=student_id,
            course_id=course_id
        )

        db.session.add(enrolment)
        db.session.commit()

    response = authenticated_client.get(
        "/api/students/export"
    )

    assert response.status_code == 200

    content = response.get_data(as_text=True)

    assert "Rahul Kumar" in content
    assert "rahul@example.com" in content
    assert "Python Programming" in content


def test_csv_export_sanitizes_formula_injection(
    authenticated_client
):

    with app.app_context():

        student = Student(
            name="=CMD()",
            email="formula@example.com",
            college="+Dangerous College",
            branch="@HACK"
        )

        db.session.add(student)
        db.session.commit()

    response = authenticated_client.get(
        "/api/students/export"
    )

    assert response.status_code == 200

    content = response.get_data(as_text=True)

    assert "'=CMD()" in content
    assert "'+Dangerous College" in content
    assert "'@HACK" in content


def test_csv_export_empty_students(authenticated_client):

    response = authenticated_client.get(
        "/api/students/export"
    )

    assert response.status_code == 200

    content = response.get_data(as_text=True)

    assert "Student ID" in content
    assert "Student Name" in content
    assert "Enrolled Courses" in content


# ==================================================
# DAY 7 - PAGINATION VALIDATION TESTS
# ==================================================

def test_students_invalid_per_page(client):

    response = client.get(
        "/api/students?per_page=0"
    )

    assert response.status_code == 400


def test_courses_invalid_per_page(client):

    response = client.get(
        "/api/courses?per_page=0"
    )

    assert response.status_code == 400


def test_students_per_page_limit(client):

    response = client.get(
        "/api/students?per_page=100"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["per_page"] == 50


def test_courses_per_page_limit(client):

    response = client.get(
        "/api/courses?per_page=100"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["per_page"] == 50


# ==================================================
# DAY 8 - AUDIT LOG TESTS
# ==================================================

def test_student_creation_creates_audit_log(authenticated_client):

    response = authenticated_client.post(
        "/api/students",
        json=valid_student_data()
    )

    assert response.status_code == 201

    with app.app_context():

        log = AuditLog.query.filter_by(
            action="CREATE",
            entity_type="Student"
        ).first()

        assert log is not None
        assert log.description is not None


def test_admin_can_access_audit_logs(authenticated_client):

    with app.app_context():

        log = AuditLog(
            action="CREATE",
            entity_type="Student",
            description="Test audit log"
        )

        db.session.add(log)
        db.session.commit()

    response = authenticated_client.get("/api/audit-logs")

    assert response.status_code == 200

    data = response.get_json()

    assert "items" in data
    assert "total" in data


def test_viewer_cannot_access_audit_logs(viewer_client):

    response = viewer_client.get("/api/audit-logs")

    assert response.status_code == 403


def test_unauthenticated_user_cannot_access_audit_logs(client):

    response = client.get("/api/audit-logs")

    assert response.status_code == 401


def test_audit_logs_pagination(authenticated_client):

    with app.app_context():

        for i in range(5):

            log = AuditLog(
                action="CREATE",
                entity_type="Student",
                description=f"Test audit log {i}"
            )

            db.session.add(log)

        db.session.commit()

    response = authenticated_client.get(
        "/api/audit-logs?page=1&per_page=2"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["total"] == 5
    assert data["page"] == 1
    assert data["per_page"] == 2
    assert len(data["items"]) == 2
    assert data["has_next"] is True

# ==================================================
# DAY 8 - LOGIN SECURITY TESTS
# ==================================================

def test_five_failed_login_attempts_lock_account(client):

    with app.app_context():

        user = User(
            name="Security Test",
            email="security@example.com",
            role="viewer"
        )

        user.set_password("CorrectPassword123")

        db.session.add(user)
        db.session.commit()

    for _ in range(5):

        client.post(
            "/login",
            data={
                "email": "security@example.com",
                "password": "WrongPassword123"
            }
        )

    with app.app_context():

        user = User.query.filter_by(
            email="security@example.com"
        ).first()

        assert user.failed_login_attempts == 5
        assert user.locked_until is not None


def test_successful_login_resets_failed_attempts(client):

    with app.app_context():

        user = User(
            name="Login Test",
            email="success@example.com",
            role="viewer",
            failed_login_attempts=3
        )

        user.set_password("CorrectPassword123")

        db.session.add(user)
        db.session.commit()

    response = client.post(
        "/login",
        data={
            "email": "success@example.com",
            "password": "CorrectPassword123"
        },
        follow_redirects=False
    )

    assert response.status_code == 302

    with app.app_context():

        user = User.query.filter_by(
            email="success@example.com"
        ).first()

        assert user.failed_login_attempts == 0
        assert user.locked_until is None
        assert user.last_failed_login_at is None


def test_old_failed_login_attempts_expire(client):

    from datetime import datetime, timedelta, timezone

    with app.app_context():

        user = User(
            name="Expiry Test",
            email="expiry@example.com",
            role="viewer",
            failed_login_attempts=4,
            last_failed_login_at=(
                datetime.now(timezone.utc) - timedelta(minutes=16)
            )
        )

        user.set_password("CorrectPassword123")

        db.session.add(user)
        db.session.commit()

    client.post(
        "/login",
        data={
            "email": "expiry@example.com",
            "password": "WrongPassword123"
        }
    )

    with app.app_context():

        user = User.query.filter_by(
            email="expiry@example.com"
        ).first()

        assert user.failed_login_attempts == 1
        assert user.locked_until is None


def test_login_attempts_use_rolling_15_minute_window(client):

    from datetime import datetime, timedelta, timezone

    with app.app_context():

        now = datetime.now(timezone.utc)

        user = User(
            name="Rolling Window Test",
            email="rolling@example.com",
            role="viewer",
            failed_login_attempts=3,
            last_failed_login_at=now - timedelta(minutes=2)
        )

        user.set_password("CorrectPassword123")

        db.session.add(user)
        db.session.commit()

        # One old attempt (16 minutes ago) and
        # three recent attempts within 15 minutes.
        attempts = [
            LoginAttempt(
                user_id=user.id,
                attempted_at=now - timedelta(minutes=16)
            ),
            LoginAttempt(
                user_id=user.id,
                attempted_at=now - timedelta(minutes=10)
            ),
            LoginAttempt(
                user_id=user.id,
                attempted_at=now - timedelta(minutes=5)
            ),
            LoginAttempt(
                user_id=user.id,
                attempted_at=now - timedelta(minutes=2)
            )
        ]

        db.session.add_all(attempts)
        db.session.commit()

    # A new failed login should remove the old attempt
    # and count the three recent attempts plus this one.
    client.post(
        "/login",
        data={
            "email": "rolling@example.com",
            "password": "WrongPassword123"
        }
    )

    with app.app_context():

        user = User.query.filter_by(
            email="rolling@example.com"
        ).first()

        assert user.failed_login_attempts == 4
        assert user.locked_until is None

        stored_attempts = LoginAttempt.query.filter_by(
            user_id=user.id
        ).all()

        assert len(stored_attempts) == 4

        window_start = datetime.now(timezone.utc) - timedelta(minutes=15)

        for attempt in stored_attempts:
            attempted_at = attempt.attempted_at

            if attempted_at.tzinfo is None:
                attempted_at = attempted_at.replace(tzinfo=timezone.utc)

            assert attempted_at >= window_start


# ==================================================
# DAY 8 - CSRF SECURITY TEST
# ==================================================

def test_login_rejects_missing_csrf_token(client):

    app.config["WTF_CSRF_ENABLED"] = True

    with app.test_request_context(
        "/login",
        method="POST",
        data={
            "email": "test@example.com",
            "password": "WrongPassword123"
        }
    ):

        with pytest.raises(CSRFError):
            csrf.protect()


# ==================================================
# DAY 9 - HELP DESK TICKET TESTS
# ==================================================

def test_user_can_create_ticket(authenticated_client):

    response = authenticated_client.post(
        "/tickets/create",
        data={
            "subject": "Unable to access course",
            "category": "Technical",
            "message": "The course page is not loading."
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    with app.app_context():
        ticket = Ticket.query.first()

        assert ticket is not None
        assert ticket.subject == "Unable to access course"
        assert ticket.category == "Technical"
        assert ticket.status == "Open"
        assert ticket.admin_reply is None


def test_user_can_view_own_tickets(authenticated_client):

    with app.app_context():
        user = User.query.filter_by(
            email="test@example.com"
        ).first()

        ticket = Ticket(
            user_id=user.id,
            subject="My ticket",
            category="Academic",
            message="Need academic support."
        )

        db.session.add(ticket)
        db.session.commit()

    response = authenticated_client.get("/tickets")

    assert response.status_code == 200
    assert b"My ticket" in response.data


def test_user_cannot_access_another_users_ticket(client):

    with app.app_context():
        user1 = User(
            name="User One",
            email="user1@example.com",
            role="viewer"
        )
        user1.set_password("Password123")

        user2 = User(
            name="User Two",
            email="user2@example.com",
            role="viewer"
        )
        user2.set_password("Password123")

        db.session.add_all([user1, user2])
        db.session.commit()

        ticket = Ticket(
            user_id=user2.id,
            subject="Private ticket",
            category="Account",
            message="Private support request."
        )

        db.session.add(ticket)
        db.session.commit()

        ticket_id = ticket.id
        user1_id = user1.id

    with client.session_transaction() as session:
        session["user_id"] = user1_id

    response = client.get(f"/tickets/{ticket_id}")

    assert response.status_code == 404


def test_unauthenticated_user_cannot_create_ticket(client):

    response = client.get("/tickets/create")

    assert response.status_code == 302
    assert "/login" in response.location


def test_admin_can_view_all_tickets(authenticated_client):

    with app.app_context():
        user1 = User(
            name="Student One",
            email="student1@example.com",
            role="viewer"
        )
        user1.set_password("Password123")

        user2 = User(
            name="Student Two",
            email="student2@example.com",
            role="viewer"
        )
        user2.set_password("Password123")

        db.session.add_all([user1, user2])
        db.session.commit()

        db.session.add_all([
            Ticket(
                user_id=user1.id,
                subject="First ticket",
                category="Academic",
                message="Academic help needed."
            ),
            Ticket(
                user_id=user2.id,
                subject="Second ticket",
                category="Technical",
                message="Technical help needed."
            )
        ])

        db.session.commit()

    response = authenticated_client.get("/admin/tickets")

    assert response.status_code == 200
    assert b"First ticket" in response.data
    assert b"Second ticket" in response.data


def test_admin_can_reply_and_update_ticket_status(authenticated_client):

    with app.app_context():
        user = User(
            name="Student",
            email="student@example.com",
            role="viewer"
        )
        user.set_password("Password123")

        db.session.add(user)
        db.session.commit()

        ticket = Ticket(
            user_id=user.id,
            subject="Login issue",
            category="Account",
            message="I cannot log in."
        )

        db.session.add(ticket)
        db.session.commit()

        ticket_id = ticket.id

    response = authenticated_client.post(
        f"/admin/tickets/{ticket_id}",
        data={
            "admin_reply": "Please reset your password.",
            "status": "In Progress"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    with app.app_context():
        ticket = db.session.get(Ticket, ticket_id)

        assert ticket.admin_reply == "Please reset your password."
        assert ticket.status == "In Progress"

        logs = AuditLog.query.filter_by(
            entity_type="Ticket",
            entity_id=ticket_id
        ).all()

        actions = [log.action for log in logs]

        assert "REPLY" in actions
        assert "STATUS_UPDATE" in actions

        for log in logs:
            assert "Please reset your password." not in (log.description or "")
            assert "I cannot log in." not in (log.description or "")


def test_viewer_cannot_access_admin_ticket_pages(viewer_client):

    response = viewer_client.get("/admin/tickets")

    assert response.status_code == 403


def test_admin_can_filter_tickets_by_status(authenticated_client):

    with app.app_context():
        user = User(
            name="Filter Student",
            email="filter@example.com",
            role="viewer"
        )
        user.set_password("Password123")

        db.session.add(user)
        db.session.commit()

        db.session.add_all([
            Ticket(
                user_id=user.id,
                subject="Open ticket",
                category="Academic",
                message="Open request.",
                status="Open"
            ),
            Ticket(
                user_id=user.id,
                subject="Resolved ticket",
                category="Technical",
                message="Resolved request.",
                status="Resolved"
            )
        ])

        db.session.commit()

    response = authenticated_client.get(
        "/admin/tickets?status=Open"
    )

    assert response.status_code == 200
    assert b"Open ticket" in response.data
    assert b"Resolved ticket" not in response.data



# ==================================================
# DAY 10 - NOTIFICATION AND SUPPORT DASHBOARD TESTS
# ==================================================


def test_admin_reply_creates_notification_for_ticket_owner(authenticated_client):

    with app.app_context():

        owner = User(
            name="Ticket Owner",
            email="owner1@example.com",
            role="viewer"
        )
        owner.set_password("Password123")

        db.session.add(owner)
        db.session.commit()

        ticket = Ticket(
            user_id=owner.id,
            subject="Login problem",
            category="Account",
            message="Unable to log in."
        )

        db.session.add(ticket)
        db.session.commit()

        ticket_id = ticket.id
        owner_id = owner.id

    response = authenticated_client.post(
        f"/admin/tickets/{ticket_id}",
        data={
            "admin_reply": "Please try resetting your password.",
            "status": "Open"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    with app.app_context():

        notification = Notification.query.filter_by(
            user_id=owner_id,
            ticket_id=ticket_id
        ).first()

        assert notification is not None
        assert "Admin replied" in notification.message
        assert notification.is_read is False


def test_resolving_ticket_sets_resolved_at_and_creates_notification(authenticated_client):

    with app.app_context():

        owner = User(
            name="Resolution Owner",
            email="owner2@example.com",
            role="viewer"
        )
        owner.set_password("Password123")

        db.session.add(owner)
        db.session.commit()

        ticket = Ticket(
            user_id=owner.id,
            subject="Technical issue",
            category="Technical",
            message="Application is not working."
        )

        db.session.add(ticket)
        db.session.commit()

        ticket_id = ticket.id
        owner_id = owner.id

    response = authenticated_client.post(
        f"/admin/tickets/{ticket_id}",
        data={
            "admin_reply": "",
            "status": "Resolved"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    with app.app_context():

        ticket = db.session.get(Ticket, ticket_id)

        assert ticket.status == "Resolved"
        assert ticket.resolved_at is not None

        notification = Notification.query.filter_by(
            user_id=owner_id,
            ticket_id=ticket_id
        ).first()

        assert notification is not None
        assert "Resolved" in notification.message


def test_reopening_resolved_ticket_clears_resolved_at(authenticated_client):

    with app.app_context():

        owner = User(
            name="Reopen Owner",
            email="owner3@example.com",
            role="viewer"
        )
        owner.set_password("Password123")

        db.session.add(owner)
        db.session.commit()

        ticket = Ticket(
            user_id=owner.id,
            subject="Reopen request",
            category="Academic",
            message="Please check this issue.",
            status="Resolved"
        )

        db.session.add(ticket)
        db.session.commit()

        ticket_id = ticket.id
        owner_id = owner.id

    # First resolve timestamp is created through the admin route.
    response = authenticated_client.post(
        f"/admin/tickets/{ticket_id}",
        data={
            "admin_reply": "",
            "status": "In Progress"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    with app.app_context():

        ticket = db.session.get(Ticket, ticket_id)

        assert ticket.status == "In Progress"
        assert ticket.resolved_at is None

        notification = Notification.query.filter_by(
            user_id=owner_id,
            ticket_id=ticket_id
        ).first()

        assert notification is not None
        assert "In Progress" in notification.message


def test_notifications_page_displays_only_current_users_notifications(client):

    with app.app_context():

        user1 = User(
            name="First User",
            email="first@example.com",
            role="viewer"
        )
        user1.set_password("Password123")

        user2 = User(
            name="Second User",
            email="second@example.com",
            role="viewer"
        )
        user2.set_password("Password123")

        db.session.add_all([user1, user2])
        db.session.commit()

        ticket1 = Ticket(
            user_id=user1.id,
            subject="First user's ticket",
            category="Account",
            message="First request."
        )

        ticket2 = Ticket(
            user_id=user2.id,
            subject="Second user's ticket",
            category="Technical",
            message="Second request."
        )

        db.session.add_all([ticket1, ticket2])
        db.session.commit()

        notification1 = Notification(
            user_id=user1.id,
            ticket_id=ticket1.id,
            message="First user's notification"
        )

        notification2 = Notification(
            user_id=user2.id,
            ticket_id=ticket2.id,
            message="Second user's notification"
        )

        db.session.add_all([notification1, notification2])
        db.session.commit()

        user1_id = user1.id

    with client.session_transaction() as session:
        session["user_id"] = user1_id

    response = client.get("/notifications")

    assert response.status_code == 200
    assert b"First user's notification" in response.data
    assert b"Second user's notification" not in response.data


def test_user_cannot_mark_another_users_notification_as_read(client):

    with app.app_context():

        user1 = User(
            name="Notification Owner",
            email="notification-owner@example.com",
            role="viewer"
        )
        user1.set_password("Password123")

        user2 = User(
            name="Other User",
            email="other-user@example.com",
            role="viewer"
        )
        user2.set_password("Password123")

        db.session.add_all([user1, user2])
        db.session.commit()

        ticket = Ticket(
            user_id=user2.id,
            subject="Private ticket",
            category="Account",
            message="Private request."
        )

        db.session.add(ticket)
        db.session.commit()

        notification = Notification(
            user_id=user2.id,
            ticket_id=ticket.id,
            message="Private notification"
        )

        db.session.add(notification)
        db.session.commit()

        notification_id = notification.id
        user1_id = user1.id

    # Log in as user1, who does not own the notification.
    with client.session_transaction() as session:
        session["user_id"] = user1_id

    response = client.post(
        f"/notifications/{notification_id}/read"
    )

    assert response.status_code == 404

    with app.app_context():

        notification = db.session.get(
            Notification,
            notification_id
        )

        assert notification.is_read is False


def test_mark_all_read_only_updates_current_users_notifications(client):

    with app.app_context():

        user1 = User(
            name="First Reader",
            email="reader1@example.com",
            role="viewer"
        )
        user1.set_password("Password123")

        user2 = User(
            name="Second Reader",
            email="reader2@example.com",
            role="viewer"
        )
        user2.set_password("Password123")

        db.session.add_all([user1, user2])
        db.session.commit()

        ticket1 = Ticket(
            user_id=user1.id,
            subject="Reader one ticket",
            category="Account",
            message="First ticket."
        )

        ticket2 = Ticket(
            user_id=user2.id,
            subject="Reader two ticket",
            category="Technical",
            message="Second ticket."
        )

        db.session.add_all([ticket1, ticket2])
        db.session.commit()

        notification1 = Notification(
            user_id=user1.id,
            ticket_id=ticket1.id,
            message="First notification"
        )

        notification2 = Notification(
            user_id=user2.id,
            ticket_id=ticket2.id,
            message="Second notification"
        )

        db.session.add_all([notification1, notification2])
        db.session.commit()

        notification1_id = notification1.id
        notification2_id = notification2.id
        user1_id = user1.id

    with client.session_transaction() as session:
        session["user_id"] = user1_id

    response = client.post("/notifications/read-all")

    assert response.status_code == 302

    with app.app_context():

        notification1 = db.session.get(
            Notification,
            notification1_id
        )

        notification2 = db.session.get(
            Notification,
            notification2_id
        )

        assert notification1.is_read is True
        assert notification2.is_read is False


def test_support_dashboard_is_admin_only(client):

    with app.app_context():

        admin = User(
            name="Dashboard Admin",
            email="dashboard-admin@example.com",
            role="admin"
        )
        admin.set_password("Password123")

        viewer = User(
            name="Dashboard Viewer",
            email="dashboard-viewer@example.com",
            role="viewer"
        )
        viewer.set_password("Password123")

        db.session.add_all([admin, viewer])
        db.session.commit()

        admin_id = admin.id
        viewer_id = viewer.id

    # Check admin access
    with client.session_transaction() as session:
        session["user_id"] = admin_id

    admin_response = client.get("/admin/support-dashboard")

    # Check viewer access
    with client.session_transaction() as session:
        session["user_id"] = viewer_id

    viewer_response = client.get("/admin/support-dashboard")

    assert admin_response.status_code == 200
    assert viewer_response.status_code == 403