
import pytest
from app import app, db, User, Student


@pytest.fixture
def client(tmp_path):

    test_db = tmp_path / "test_students.db"

    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{test_db}",
        "SECRET_KEY": "test-secret-key"
    })

    with app.app_context():
        db.drop_all()
        db.create_all()

        yield app.test_client()

        db.session.remove()
        db.drop_all()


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


def valid_student_data():
    return {
        "name": "Rahul Kumar",
        "email": "rahul@example.com",
        "college": "ABC Engineering College",
        "branch": "CSE"
    }


# TEST 1: GET API should return 200 with pagination

def test_get_students_api(client):

    response = client.get("/api/students")

    assert response.status_code == 200
    assert response.is_json

    data = response.get_json()

    assert data["students"] == []
    assert data["pagination"]["total_students"] == 0
    assert data["pagination"]["page"] == 1
    assert data["pagination"]["per_page"] == 10


# TEST 2: Valid authenticated POST should return 201

def test_create_student_api_success(authenticated_client):

    response = authenticated_client.post(
        "/api/students",
        json=valid_student_data()
    )

    assert response.status_code == 201

    data = response.get_json()

    assert data["message"] == "Student registered successfully."
    assert data["student"]["name"] == "Rahul Kumar"


# TEST 3: Invalid email should return 400

def test_create_student_invalid_email(authenticated_client):

    data = valid_student_data()
    data["email"] = "invalid-email"

    response = authenticated_client.post(
        "/api/students",
        json=data
    )

    assert response.status_code == 400
    assert "valid email" in response.get_json()["error"].lower()


# TEST 4: Unauthenticated POST should return 401

def test_create_student_unauthenticated(client):

    response = client.post(
        "/api/students",
        json=valid_student_data()
    )

    assert response.status_code == 401
    assert response.is_json
    assert "error" in response.get_json()


# TEST 5: Wrong login password should fail

def test_login_wrong_password(client):

    with app.app_context():

        user = User(
            name="Test User",
            email="test@example.com"
        )

        user.set_password("CorrectPassword123")

        db.session.add(user)
        db.session.commit()

    response = client.post(
        "/login",
        data={
            "email": "test@example.com",
            "password": "WrongPassword123"
        },
        follow_redirects=True
    )

    assert b"Incorrect email or password" in response.data

    with client.session_transaction() as session:
        assert "user_id" not in session


# TEST 6: Unauthenticated user accessing Add Student page

def test_add_student_unauthenticated_redirects_to_login(client):

    response = client.get("/add", follow_redirects=False)

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


# TEST 7: GET student by ID should return student details

def test_get_student_by_id(authenticated_client):

    create_response = authenticated_client.post(
        "/api/students",
        json=valid_student_data()
    )

    student_id = create_response.get_json()["student"]["id"]

    response = authenticated_client.get(
        f"/api/students/{student_id}"
    )

    assert response.status_code == 200
    assert response.is_json
    assert response.get_json()["student"]["name"] == "Rahul Kumar"


# TEST 8: GET non-existing student should return 404

def test_get_nonexistent_student(authenticated_client):

    response = authenticated_client.get("/api/students/999")

    assert response.status_code == 404
    assert response.is_json
    assert "error" in response.get_json()


# TEST 9: Unauthenticated PUT should return 401

def test_update_student_unauthenticated(client):

    response = client.put(
        "/api/students/1",
        json=valid_student_data()
    )

    assert response.status_code == 401
    assert response.is_json
    assert "error" in response.get_json()


# TEST 10: Unauthenticated DELETE should return 401

def test_delete_student_unauthenticated(client):

    response = client.delete("/api/students/1")

    assert response.status_code == 401
    assert response.is_json
    assert "error" in response.get_json()
