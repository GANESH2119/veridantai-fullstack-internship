import pytest

from app import app, db, User, Student, get_database_uri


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

        # Reset database before every test
        db.session.remove()
        db.drop_all()
        db.create_all()

        test_client = app.test_client()

        yield test_client

        # Clean up after every test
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
# VALID STUDENT DATA
# ==================================================

def valid_student_data():

    return {
        "name": "Rahul Kumar",
        "email": "rahul@example.com",
        "college": "ABC Engineering College",
        "branch": "CSE"
    }


# ==================================================
# HELPER: CREATE STUDENT
# ==================================================

def create_test_student():

    student = Student(**valid_student_data())

    db.session.add(student)
    db.session.commit()

    return student.id


# ==================================================
# TEST 1: GET STUDENTS API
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


# ==================================================
# TEST 2: CREATE STUDENT SUCCESS
# ==================================================

def test_create_student_api_success(authenticated_client):

    response = authenticated_client.post(
        "/api/students",
        json=valid_student_data()
    )

    assert response.status_code == 201

    data = response.get_json()

    assert "student" in data
    assert data["student"]["name"] == "Rahul Kumar"


# ==================================================
# TEST 3: CREATE STUDENT INVALID EMAIL
# ==================================================

def test_create_student_invalid_email(authenticated_client):

    data = valid_student_data()
    data["email"] = "invalid-email"

    response = authenticated_client.post(
        "/api/students",
        json=data
    )

    assert response.status_code == 400


# ==================================================
# TEST 4: CREATE STUDENT WITHOUT LOGIN
# ==================================================

def test_create_student_without_login(client):

    response = client.post(
        "/api/students",
        json=valid_student_data()
    )

    assert response.status_code == 401


# ==================================================
# TEST 5: GET STUDENT BY ID
# ==================================================

def test_get_student_by_id(client):

    with app.app_context():
        student_id = create_test_student()

    response = client.get(
        f"/api/students/{student_id}"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["student"]["name"] == "Rahul Kumar"


# ==================================================
# TEST 6: GET NON-EXISTING STUDENT
# ==================================================

def test_get_student_not_found(client):

    response = client.get("/api/students/9999")

    assert response.status_code == 404


# ==================================================
# TEST 7: UPDATE STUDENT SUCCESS
# ==================================================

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


# ==================================================
# TEST 8: UPDATE STUDENT WITH INVALID DATA
# ==================================================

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


# ==================================================
# TEST 9: UPDATE NON-EXISTING STUDENT
# ==================================================

def test_update_student_not_found(authenticated_client):

    response = authenticated_client.put(
        "/api/students/9999",
        json=valid_student_data()
    )

    assert response.status_code == 404


# ==================================================
# TEST 10: UPDATE WITHOUT LOGIN
# ==================================================

def test_update_student_without_login(client):

    response = client.put(
        "/api/students/1",
        json=valid_student_data()
    )

    assert response.status_code == 401


# ==================================================
# TEST 11: DELETE STUDENT SUCCESS
# ==================================================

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


# ==================================================
# TEST 12: DELETE NON-EXISTING STUDENT
# ==================================================

def test_delete_student_not_found(authenticated_client):

    response = authenticated_client.delete(
        "/api/students/9999"
    )

    assert response.status_code == 404


# ==================================================
# TEST 13: DELETE WITHOUT LOGIN
# ==================================================

def test_delete_student_without_login(client):

    response = client.delete("/api/students/1")

    assert response.status_code == 401


# ==================================================
# TEST 14: DATABASE URL CONFIGURATION
# ==================================================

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


# ==================================================
# TEST 15: SQLITE FALLBACK
# ==================================================

def test_sqlite_fallback_when_database_url_missing(monkeypatch):

    monkeypatch.delenv("DATABASE_URL", raising=False)

    database_uri = get_database_uri()

    assert database_uri == "sqlite:///students.db"


# ==================================================
# TEST 16: LIVE STUDENTS PAGE
# ==================================================

def test_live_students_page_returns_200(client):

    response = client.get("/students/live")

    assert response.status_code == 200

    assert b"Live Student Directory" in response.data


# ==================================================
# TEST 17: SEARCH AND PAGINATION
# ==================================================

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


# ==================================================
# TEST 18: INVALID PAGE NUMBER
# ==================================================

def test_students_api_invalid_page(client):

    response = client.get(
        "/api/students?page=0"
    )

    assert response.status_code == 400


# ==================================================
# TEST 19: DUPLICATE EMAIL
# ==================================================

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


# ==================================================
# TEST 20: LOGIN PAGE
# ==================================================

def test_login_page_loads(client):

    response = client.get("/login")

    assert response.status_code == 200


# ==================================================
# TEST 21: REGISTER PAGE
# ==================================================

def test_register_page_loads(client):

    response = client.get("/register")

    assert response.status_code == 200