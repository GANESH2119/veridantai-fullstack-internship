# Day 8 â€“ StudentHub: Audit Logging, Login Security & CI

![Day 8 Tests](https://github.com/GANESH2119/veridantai-fullstack-internship/actions/workflows/tests.yml/badge.svg?branch=main)

A secure and enhanced Student Management System built using Flask, SQLAlchemy, and PostgreSQL. Day 8 focuses on application accountability, authentication security, CSRF protection, automated testing, and continuous integration.

## Project Overview

StudentHub is a web-based student management application that allows administrators to manage students, courses, and enrolments.

This update introduces an audit logging system to track important application activities, login protection against repeated failed authentication attempts, CSRF security for form submissions and API requests, and automated testing through GitHub Actions.

## Key Features

### 1. Audit Logging
- Implemented an `audit_logs` database table.
- Records important application activities.
- Tracks Student, Course, and Enrolment creation, updates, and deletions.
- Records CSV export activities.
- Stores actor information, action type, entity details, and timestamps.
- Helps administrators monitor application activity.

### 2. Admin Audit Log API
- Created an admin-only audit log endpoint.
- Supports paginated audit log retrieval.
- Supports filtering by action and entity type.
- Restricts unauthorized users from accessing audit records.

**Endpoint:**

`GET /api/audit-logs`

**Supported query parameters:**
- `page` â€“ Page number.
- `per_page` â€“ Number of records per page.
- `action` â€“ Filter by action type.
- `entity_type` â€“ Filter by entity type.

### 3. Login Protection
- Tracks failed login attempts.
- Locks an account after 5 consecutive failed login attempts.
- Applies a 15-minute account lockout.
- Resets failed login attempts after successful authentication.
- Prevents authentication attempts while an account is locked.

### 4. CSRF Protection
- Integrated Flask-WTF CSRF protection.
- Protects form submissions against Cross-Site Request Forgery.
- Uses CSRF tokens in HTML forms.
- Includes CSRF headers in JavaScript-based API requests.
- Configured CSRF token validation for application requests.

### 5. Automated Testing
- Expanded the automated test suite.
- Added tests for audit log creation and access permissions.
- Added pagination testing for audit logs.
- Added login lockout testing.
- Added successful login reset testing.
- Added CSRF token validation testing.

**Test Results:** 78 tests passed.

### 6. GitHub Actions â€“ Continuous Integration
- Integrated GitHub Actions for automated testing.
- Runs the test suite on pushes to the main branch.
- Runs automated tests for pull requests targeting main.
- Installs project dependencies automatically.
- Uses SQLite for the automated test environment.

## Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, Flask |
| Database | PostgreSQL, SQLite (Testing) |
| ORM | Flask-SQLAlchemy |
| Database Migrations | Flask-Migrate, Alembic |
| Authentication | Flask-Login |
| Security | Flask-WTF, CSRF Protection |
| Frontend | HTML, CSS, JavaScript, Bootstrap |
| Testing | Pytest |
| CI/CD | GitHub Actions |
| Version Control | Git, GitHub |

## Project Structure

```text
Day-8/
â”‚
â”œâ”€â”€ app.py
â”œâ”€â”€ requirements.txt
â”œâ”€â”€ README.md
â”œâ”€â”€ SELF-ASSESSMENT.md
â”‚
â”œâ”€â”€ docs/
â”‚
â”œâ”€â”€ migrations/
â”‚
â”œâ”€â”€ static/
â”‚   â”œâ”€â”€ css/
â”‚   â””â”€â”€ js/
â”‚
â”œâ”€â”€ templates/
â”‚
â”œâ”€â”€ tests/
â”‚   â”œâ”€â”€ conftest.py
â”‚   â””â”€â”€ test_app.py
â”‚
â””â”€â”€ .github/
    â””â”€â”€ workflows/
        â””â”€â”€ tests.yml
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/GANESH2119/veridantai-fullstack-internship.git
```

### 2. Navigate to Day-8

```bash
cd veridantai-fullstack-internship/Day-8
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a `.env` file in the Day-8 directory.

```env
SECRET_KEY=your-secure-secret-key
DATABASE_URL=your-database-connection-string
```

Use your own secure secret key and database connection string. Do not commit `.env` files or production credentials to GitHub.

### 7. Run the Application

```bash
python -m flask --app app run --debug
```

Open the application in your browser:

`http://127.0.0.1:5000`

## Running Automated Tests

Run the complete test suite:

```bash
pytest -v
```

### Test Results

- Total tests: 78
- Passed: 78
- Failed: 0

The automated tests cover application functionality, authentication, authorization, audit logging, pagination, login protection, and CSRF validation.

## Continuous Integration

GitHub Actions automatically executes the test suite when code is pushed to the main branch or when a pull request targets the main branch.

The workflow is maintained at:

`.github/workflows/tests.yml`

Check the Actions tab in the GitHub repository for workflow execution results.

## Security Improvements

- Role-based access control.
- Failed login attempt tracking.
- Temporary account lockout.
- CSRF protection.
- Admin-only audit log access.
- Environment-based secret configuration.
- Automated security-related tests.

## Learning Outcomes

Through this task, I gained practical experience in:

- Implementing database-backed audit logging.
- Tracking user activities in Flask applications.
- Building protected and paginated API endpoints.
- Implementing authentication lockout mechanisms.
- Integrating CSRF protection into forms and JavaScript requests.
- Writing automated tests using Pytest.
- Configuring GitHub Actions for continuous integration.
- Improving application security and maintainability.

## Project Information

**Project:** StudentHub â€“ Day 8  
**Repository:** [Veridantai Full Stack Internship](https://github.com/GANESH2119/veridantai-fullstack-internship)  
**Developer:** Ganesh Pudi  
**Focus:** Audit Logging, Login Protection, CSRF Security, Automated Testing, and CI