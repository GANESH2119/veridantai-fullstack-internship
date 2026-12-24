# Day 7 – StudentHub: User Roles, Search & CSV Export

A Flask-based Student Management System enhanced with role-based access control, student and course search, pagination, and secure CSV export functionality.

## Project Overview

Day 7 focuses on improving StudentHub with role-based permissions, efficient data retrieval, and administrative reporting.

The application supports two user roles:

- **Admin:** Can manage students, courses, and enrolments.
- **Viewer:** Can access dashboard information and view records without modifying data.

## Features

### 1. User Role Management
- Implemented Admin and Viewer roles.
- New users receive the Viewer role by default.
- Role-based access control for protected operations.
- Unauthorized mutation requests from Viewers return HTTP 403.

### 2. Student Management
- Search students.
- Filter students by branch.
- Filter students by course.
- Pagination support.
- Admin-only student creation, editing, and deletion.

### 3. Course Management
- Search courses by name.
- Pagination support.
- Admin-only course creation and deletion.
- View available course information.

### 4. CSV Export
- Admin-only student CSV export.
- Includes student ID, name, email, college, branch, enrolled courses, and registration date.
- CSV formula injection protection for values beginning with `=`, `+`, `-`, and `@`.
- Automatic CSV file download.

### 5. Testing
- Automated tests using Pytest.
- Authentication and authorization tests.
- Admin and Viewer permission tests.
- Student and course API tests.
- Search, pagination, and CSV export tests.

**Test Result:** 70 tests passed.

## Technology Stack

- Python
- Flask
- Flask-Login
- Flask-SQLAlchemy
- PostgreSQL
- Flask-Migrate / Alembic
- HTML
- CSS
- JavaScript
- Pytest
- Gunicorn
- Render

## Project Structure

```text
Day-7/
│
├── app.py
├── requirements.txt
├── README.md
│
├── migrations/
│   └── versions/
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
└── tests/
    └── test_app.py
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/GANESH2119/veridantai-fullstack-internship.git
```

### 2. Navigate to Day-7

```bash
cd veridantai-fullstack-internship/Day-7
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file locally with the required configuration:

```env
SECRET_KEY=your-secret-key
DATABASE_URL=your-postgresql-database-url
```

Do not commit `.env` or expose database credentials.

### 6. Apply Database Migrations

```bash
flask --app app db upgrade
```

### 7. Run the Application

```bash
flask --app app run
```

Open the local application at:

```text
http://127.0.0.1:5000
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/students` | Retrieve students with search, filters, and pagination |
| GET | `/api/courses` | Retrieve courses with search and pagination |
| GET | `/api/students/export` | Export student records as CSV (Admin only) |

### Student API Query Parameters

- `search` – Search student records.
- `branch` – Filter by branch.
- `course_id` – Filter by course.
- `page` – Select page number.
- `per_page` – Set records per page.

### Course API Query Parameters

- `search` – Search courses by name.
- `page` – Select page number.
- `per_page` – Set records per page.

## Role Permissions

| Operation | Admin | Viewer |
|---|---|---|
| View Dashboard | Yes | Yes |
| View Students | Yes | Yes |
| Add Student | Yes | No |
| Edit Student | Yes | No |
| Delete Student | Yes | No |
| View Courses | Yes | Yes |
| Add Course | Yes | No |
| Delete Course | Yes | No |
| Manage Enrolments | Yes | No |
| Export CSV | Yes | No |

## Running Tests

Run the automated test suite:

```bash
pytest -v
```

**Verification Result: 70 passed**

## Database Migration

The project uses Flask-Migrate and Alembic to manage database schema changes.

The Day-7 migration introduces user roles and updates existing user records.

## Deployment

The application is deployed using Render with PostgreSQL as the production database and Gunicorn as the application server.

## Author

**Ganesh Pudi**

GitHub: https://github.com/GANESH2119

Repository: https://github.com/GANESH2119/veridantai-fullstack-internship

---

*Day 7 – Full Stack Development Internship*