import pytest

from app import (
    app,
    db,
    User,
    Student,
    Course,
    Enrolment,
    get_database_uri
)


# ==================================================
# TEST CLIENT FIXTURE
# ==================================================

@pytest.fixture
def client():

    app.config.update({
        "TESTING": True,
        "SECRET_KEY": "test-secret-key"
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
# AUTHENTICATED CLIENT FIXTURE
# ==================================================

@pytest.fixture
def authenticated_client(client):

    with app.app_context():

        user = User(
            name="Test User",
            email="test@example.com"
        )

        user.set_password("TestPassword123")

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