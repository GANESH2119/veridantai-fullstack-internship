# StudentHub - Notifications & Support Analytics

A full-stack Student Management and Help Desk application built using Flask, SQLAlchemy, SQLite/PostgreSQL, and a responsive web interface.

**Day-10** enhances the Help Desk system with automated user notifications, ticket resolution tracking, and an administrator-only Support Dashboard with ticket analytics.

## Features

### 1. User Authentication
- User registration and login.
- Secure password hashing.
- Session-based authentication.
- Protected routes.
- CSRF protection.
- Login attempt tracking and account lockout.

### 2. Role-Based Access Control
- Admin and Viewer roles.
- Admin-only management operations.
- Restricted administrative pages.
- Server-side authorization checks.

### 3. Student Management
- Add, edit, and delete student records.
- View student information.
- Search and filter students.
- Pagination support.
- CSV export with formula-injection protection.

### 4. Course Management
- Create and manage courses.
- Search courses by name.
- Track course information.
- Admin-only course management.

### 5. Enrolment Management
- Enrol students into courses.
- Track student-course relationships.
- Prevent duplicate enrolments.
- View enrolment information.

### 6. Dashboard
- Total students.
- Total courses.
- Total enrolments.
- Dashboard statistics.

### 7. Audit Logging
- Track important application activities.
- Record actor, action, and entity information.
- Admin-only audit log access.
- Avoid storing sensitive ticket messages and replies in audit descriptions.

### 8. Help Desk & Ticket Management

**Student Features**
- Create support tickets.
- Select ticket categories.
- View personal support tickets.
- Track ticket status.
- View administrator responses.
- Access only their own tickets.

**Administrator Features**
- View all support tickets.
- Filter tickets by status and category.
- View individual ticket details.
- Reply to student requests.
- Update ticket status.
- Manage support tickets.

**Supported Categories**
- Academic
- Technical
- Account
- Other

**Ticket Statuses**
- Open
- In Progress
- Resolved

### 9. Notifications --- Day 10

- Automatically notify ticket owners when an administrator replies.
- Notify ticket owners when their ticket status changes.
- Display unread notification count in the navigation menu.
- Dedicated notifications page.
- Mark individual notifications as read.
- Mark all notifications as read.
- Paginated notification listing.
- User-specific notification access.
- Prevent users from accessing or modifying other users' notifications.

### 10. Ticket Resolution Tracking --- Day 10

- Added `resolved_at` timestamp to support tickets.
- Automatically record the resolution timestamp when a ticket is marked Resolved.
- Clear the resolution timestamp when a resolved ticket is reopened.
- Maintain ticket resolution information for analytics.

### 11. Administrator Support Dashboard --- Day 10

An admin-only dashboard providing support performance insights.

**Ticket Statistics**
- Open ticket count.
- In Progress ticket count.
- Resolved ticket count.

**Support Analytics**
- Tickets grouped by category.
- Average ticket resolution time in hours.
- Tickets remaining unresolved for more than two days.
- Quick access to overdue ticket details.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| Flask-SQLAlchemy | ORM and database operations |
| Flask-Migrate | Database migrations |
| Flask-WTF | CSRF protection |
| SQLite | Local development database |
| PostgreSQL | Production database |
| HTML5 | Page structure |
| CSS3 | Styling and responsive UI |
| JavaScript | Frontend interactions |
| Pytest | Automated testing |
| GitHub Actions | Continuous Integration |
| Render | Deployment |

## Project Structure

```text
veridantai-fullstack-internship/
|
|-- .github/
|   |-- workflows/
|       |-- day10-tests.yml
|
|-- Day-10/
    |-- app.py
    |-- requirements.txt
    |-- README.md
    |-- .gitignore
    |-- migrations/
    |-- static/
    |-- templates/
    |   |-- notifications.html
    |   |-- admin_support_dashboard.html
    |-- tests/
        |-- test_app.py

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/GANESH2119/veridantai-fullstack-internship.git
```

### 2. Navigate to Day-10

```bash
cd veridantai-fullstack-internship/Day-10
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

Windows PowerShell:

```powershell
$env:SECRET_KEY = "your-local-secret-key"
$env:DATABASE_URL = "sqlite:///studenthub.db"
$env:ADMIN_EMAIL = "your-admin-email@example.com"
```

For production, configure a secure secret key, PostgreSQL database URL, and administrator email through the deployment platform's environment settings.

Never commit passwords, secret keys, `.env` files, or database credentials.

### 7. Apply Database Migrations

```bash
python -m flask db upgrade
```

### 8. Start the Application

```bash
python app.py
```

Open the application:

```text
http://127.0.0.1:5000
```

## Database Migrations

Database schema changes are managed using Flask-Migrate and Alembic.

Create a migration:

```bash
python -m flask db migrate -m "Migration description"
```

Apply migrations:

```bash
python -m flask db upgrade
```

Check the current migration:

```bash
python -m flask db current
```

## Running Tests

Run the complete automated test suite:

```bash
python -m pytest tests/test_app.py -v
```

Run notification-related tests:

```bash
python -m pytest tests/test_app.py -k "notification" -v
```

Run support dashboard tests:

```bash
python -m pytest tests/test_app.py -k "support_dashboard" -v
```

The test suite covers authentication, authorization, ticket management, notifications, notification ownership, ticket resolution tracking, and Support Dashboard access.

## Continuous Integration

GitHub Actions provides automated testing whenever changes are pushed to the repository.

The CI workflow validates application functionality and helps identify regressions.

## Security Practices

- Secure password hashing.
- Role-based access control.
- CSRF protection.
- Login attempt tracking and account lockout.
- Input validation.
- User-specific ticket access.
- User-specific notification access.
- Admin-only support management.
- Admin-only Support Dashboard.
- Audit logging.
- Environment-based configuration.
- CSV formula-injection protection.

## Deployment

The application is designed to support deployment on Render with PostgreSQL.

**Deployment URL:**  
https://veridantai-fullstack-internship.onrender.com

Deployment environment variables should be configured securely through Render.

## Repository

**GitHub:**  
https://github.com/GANESH2119/veridantai-fullstack-internship

## Day-10 Deliverables

- Notifications database model and migration.
- Ticket resolution timestamp tracking.
- Automatic notifications for ticket replies.
- Automatic notifications for ticket status changes.
- Unread notification counter.
- Notifications page with pagination.
- Individual and bulk mark-as-read functionality.
- User-specific notification access control.
- Administrator-only Support Dashboard.
- Ticket status statistics.
- Ticket category analytics.
- Average resolution time calculation.
- Overdue ticket tracking.
- Automated Day-10 tests.
- GitHub Actions CI integration.

---

**Project:** StudentHub  
**Assignment:** Day-10 --- Notifications & Support Analytics  
**Framework:** Flask  
**Database:** SQLite / PostgreSQL  
**Testing:** Pytest


