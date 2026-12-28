# Day 6 – StudentHub: Course & Enrolment Management System

A full-stack Student Management System developed using Flask, SQLAlchemy, PostgreSQL, HTML, CSS, and JavaScript.

Day 6 focuses on extending StudentHub with course management, student enrolments, dashboard analytics, database migrations, and automated testing.

## Project Overview

StudentHub is a web-based application designed to manage student records, academic courses, and course enrolments through a centralized dashboard.

The application provides authentication, student management, course management, enrolment tracking, and dashboard statistics.

## Features

### 1. User Authentication
- User registration and login.
- Secure password hashing.
- Session-based authentication.
- Protected application routes.
- Logout functionality.

### 2. Student Management
- Add new student records.
- View registered students.
- Edit student information.
- Delete student records.
- Search student records.
- Pagination support.
- Student details include name, email, college, and branch.

### 3. Course Management
- Create academic courses.
- View available courses.
- Store course descriptions.
- Maintain instructor information.
- Track course duration.
- Delete courses.

### 4. Student Enrolment Management
- Enrol students into available courses.
- Associate students with courses.
- View student enrolment details.
- Track course registrations.
- Maintain relationships between students and courses.

### 5. Dashboard Analytics
- Total registered students.
- Total available courses.
- Total enrolments.
- Database connection status.
- Course performance statistics.

### 6. Database Management
- SQLAlchemy ORM integration.
- Flask-Migrate and Alembic integration.
- Database schema migrations.
- Student, course, user, and enrolment models.
- SQLite development database support.
- PostgreSQL database configuration.

### 7. ER Diagram
- Database entity relationships documented.
- Student and course relationships represented.
- User and enrolment entities included.

Refer to `docs/ER-Diagram.md` for the database relationship documentation.

### 8. Automated Testing
- Pytest-based test suite.
- Authentication tests.
- Student CRUD tests.
- Search and pagination tests.
- Course management tests.
- Enrolment tests.
- Dashboard statistics tests.
- Database configuration tests.
- Validation and error-handling tests.

**Test Result: 41 passed.**

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| Flask-Login | User authentication |
| Flask-SQLAlchemy | Database ORM |
| PostgreSQL | Production database |
| SQLite | Local development database |
| Flask-Migrate | Database migrations |
| Alembic | Schema version management |
| HTML5 | Frontend structure |
| CSS3 | UI styling |
| JavaScript | Frontend interactions |
| Pytest | Automated testing |
| Gunicorn | Production application server |
| Render | Application deployment |

## Project Structure

```text
Day-6/
│
├── app.py
├── requirements.txt
├── README.md
├── SELF-ASSESSMENT.md
│
├── migrations/
│   ├── versions/
│   └── ...
│
├── templates/
│   ├── base.html
│   ├── index.html
│   └── ...
│
├── static/
│   ├── css/
│   └── js/
│
├── tests/
│   └── test_app.py
│
└── docs/
    └── ER-Diagram.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/GANESH2119/veridantai-fullstack-internship.git
```

### 2. Navigate to Day-6

```bash
cd veridantai-fullstack-internship/Day-6
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a local `.env` file with the required configuration.

```env
SECRET_KEY=your-secret-key
DATABASE_URL=your-postgresql-database-url
```

For local SQLite development, the application supports its configured SQLite fallback.

**Security:** Never commit `.env` files, passwords, or database credentials to GitHub.

### 6. Apply Database Migrations

```bash
flask --app app db upgrade
```

### 7. Run the Application

```bash
flask --app app run
```

Open the application:

```text
http://127.0.0.1:5000
```

## Database Migration

The project uses Flask-Migrate and Alembic to manage database schema changes.

Day-6 migration:

- Revision ID: `634f549b9e16`
- Migration: `add_courses_and_enrolments`
- Tables include users, students, courses, and enrolments.

Apply migrations using:

```bash
flask --app app db upgrade
```

## Database Design

The application uses relational database models.

Main entities:

- **User:** Stores user account and authentication information.
- **Student:** Stores student academic and contact information.
- **Course:** Stores academic course details.
- **Enrolment:** Connects students with their registered courses.

The ER diagram is available in the `docs` directory.

## Running Tests

Execute the test suite:

```bash
pytest -v
```

### Test Results

**41 passed in 4.55 seconds.**

Tests cover student operations, authentication, courses, enrolments, dashboard statistics, database configuration, and validation.

## Deployment

The application is configured for deployment using Render and Gunicorn.

PostgreSQL is used for production database configuration.

## Author

**Ganesh Pudi**

GitHub: https://github.com/GANESH2119

Repository: https://github.com/GANESH2119/veridantai-fullstack-internship

---

*Day 6 – Full Stack Development Internship*
