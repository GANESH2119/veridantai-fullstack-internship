# StudentHub – Student Management System

StudentHub is a web-based Student Management System developed using Python Flask, HTML, CSS, JavaScript, and SQLite. It provides user authentication, student record management, and RESTful API operations with input validation and error handling.

## Project Information

| Detail | Information |
|---|---|
| Project Name | StudentHub |
| Developer | Ganesh Pudi |
| Project | Day-4 – Full Stack Web Development Internship |
| Backend | Python Flask |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| API Format | REST API (JSON) |
| Testing | Pytest |

## Technologies Used

- Python
- Flask
- Flask-SQLAlchemy
- SQLite
- HTML5
- CSS3
- JavaScript
- REST API
- Postman
- Pytest
- Gunicorn
- python-dotenv

## Features

### User Authentication
- User registration and login.
- Password hashing.
- Session-based authentication.
- Protected student management routes.
- Logout functionality.

### Student Management
- Add new student records.
- View student information.
- Update existing student details.
- Delete student records.
- Store student creation date and time.
- Validate student information.
- Prevent duplicate email addresses.

### REST API
- Retrieve all student records.
- Retrieve a student using their ID.
- Create student records through POST.
- Update student records through PUT.
- Delete student records through DELETE.
- Search students using query parameters.
- Paginate student records.
- Return JSON responses with appropriate HTTP status codes.

### Validation and Error Handling
- Validate required fields.
- Validate email addresses.
- Handle duplicate email addresses.
- Return appropriate JSON error responses.
- Handle unauthorized requests.
- Handle missing student records.
- Handle unsupported API methods.

## Project Structure

```text
Day-4/
│
├── app.py
├── requirements.txt
├── .env
├── .gitignore
│
├── instance/
│   └── studenthub.db
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── add_student.html
│   └── edit_student.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│
├── tests/
│   └── test_app.py
│
└── docs/
    └── Day-4-Student-API.postman_collection.json
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/GANESH2119/veridantai-fullstack-internship.git
```

### 2. Navigate to Day-4

```bash
cd veridantai-fullstack-internship/Day-4
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a `.env` file in the Day-4 directory.

```env
SECRET_KEY=your_generated_secret_key
```

Use a secure, randomly generated secret key. Do not commit the `.env` file to GitHub.

### 7. Run the Application

```bash
python app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

## REST API Documentation

Base URL:

```text
http://127.0.0.1:5000
```

### API Endpoints

| HTTP Method | Endpoint | Description | Status Code |
|---|---|---|---|
| GET | `/api/students` | Retrieve all students | 200 |
| GET | `/api/students/<id>` | Retrieve a student by ID | 200 |
| POST | `/api/students` | Create a student | 201 |
| PUT | `/api/students/<id>` | Update a student | 200 |
| DELETE | `/api/students/<id>` | Delete a student | 204 |

### 1. Get All Students

```http
GET /api/students
```

Retrieves student records with pagination and search support.

Optional query parameters:

| Parameter | Description | Default |
|---|---|---|
| search | Search student records | Empty |
| page | Page number | 1 |
| per_page | Records per page (maximum 50) | 10 |

Example:

```http
GET /api/students?page=1&per_page=10
```

Search example:

```http
GET /api/students?search=Rahul
```

### 2. Get Student by ID

```http
GET /api/students/1
```

Retrieves the details of a specific student.

Returns `404 Not Found` if the student does not exist.

### 3. Create Student

```http
POST /api/students
```

Request body:

```json
{
    "name": "Rahul Kumar",
    "email": "rahul@example.com",
    "college": "ABC Engineering College",
    "branch": "CSE"
}
```

Successful response: `201 Created`

### 4. Update Student

```http
PUT /api/students/1
```

Request body:

```json
{
    "name": "Rahul Kumar",
    "email": "rahul@example.com",
    "college": "ABC Engineering College",
    "branch": "CSE-AI"
}
```

Successful response: `200 OK`

Authentication is required.

### 5. Delete Student

```http
DELETE /api/students/1
```

Deletes the specified student record.

Successful response: `204 No Content`

Authentication is required.

## HTTP Status Codes

| Status Code | Description |
|---|---|
| 200 | Request successful |
| 201 | Resource created successfully |
| 204 | Resource deleted successfully |
| 400 | Bad request |
| 401 | Unauthorized |
| 404 | Resource not found |
| 405 | Method not allowed |
| 409 | Duplicate resource conflict |
| 500 | Internal server error |

## API Testing with Postman

The REST API endpoints were tested using Postman.

The Postman collection is available in:

```text
docs/Day-4-Student-API.postman_collection.json
```

The collection includes:

- Get All Students
- Get Student By ID
- Create Student
- Update Student
- Delete Student

## Automated Testing

The application uses Pytest for automated testing.

Run the test suite:

```bash
python -m pytest -v
```

The test cases cover:

- Retrieving student records.
- Creating student records.
- Invalid email validation.
- Unauthorized API requests.
- Login authentication.
- Protected student routes.
- Retrieving a student by ID.
- Handling non-existent student records.
- Unauthorized PUT requests.
- Unauthorized DELETE requests.

**Test Result:** 10 tests passed.

## Deployment

The application is configured to use Gunicorn as its production WSGI server.

Start the application using:

```bash
gunicorn app:app
```

The deployment platform must have the following environment variable configured:

```text
SECRET_KEY
```

**Live Application URL:** To be added after deployment.

## Security Practices

- Passwords are stored using secure password hashing.
- Secret keys are maintained through environment variables.
- `.env` files are excluded from version control.
- Database files are excluded from version control.
- Protected operations require authentication.
- API requests are validated before database operations.

## Learning Outcomes

- Developed a Flask-based web application.
- Implemented user authentication and session management.
- Performed CRUD operations using SQLite.
- Designed and implemented RESTful API endpoints.
- Implemented pagination and search functionality.
- Handled API errors using JSON responses.
- Tested API endpoints using Postman.
- Created automated test cases using Pytest.
- Configured application dependencies and environment variables.
- Prepared the application for production deployment.

## Developer

**Ganesh Pudi**

B.Tech – Computer Science and Engineering (AI & Data Science)

GitHub: https://github.com/GANESH2119

## Conclusion

StudentHub demonstrates the development of a full-stack student management application using Flask, SQLite, and REST APIs. The project includes authentication, student record management, API validation, pagination, error handling, and automated testing.