# StudentHub – Help Desk & Ticket Management

A full-stack Student Management System built using Flask, SQLAlchemy, SQLite/PostgreSQL, and Bootstrap-inspired responsive UI.

Day-9 introduces a Help Desk and Ticket Management System that allows students to raise support requests and administrators to manage, respond to, and track tickets.

## Features

### 1. User Authentication
- User registration and login.
- Secure password hashing.
- Session-based authentication.
- Protected routes.
- CSRF protection for forms and requests.
- Login security with failed-attempt tracking and account lockout.

### 2. Role-Based Access Control
- Admin and Viewer roles.
- Admin-only management operations.
- Restricted access to administrative pages.
- Unauthorized requests are rejected.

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
- Dashboard statistics.
- Total students.
- Total courses.
- Total enrolments.

### 7. Audit Logging
- Track important application activities.
- Record student and ticket operations.
- Store actor and action information.
- Admin-only audit log access.
- Avoid storing sensitive ticket messages and replies in audit descriptions.

### 8. Help Desk & Ticket Management – Day 9

**Student Features**
- Create support tickets.
- Select a ticket category.
- Add a subject and detailed message.
- View personal support tickets.
- Track ticket status.
- View administrator responses.
- Access only their own tickets.

**Administrator Features**
- View all student support tickets.
- Filter tickets by status.
- Filter tickets by category.
- View individual ticket details.
- Reply to student support requests.
- Update ticket status.
- Paginated ticket management.

**Supported Ticket Categories**
- Academic
- Technical
- Account
- Other

**Ticket Statuses**
- Open
- In Progress
- Resolved

### 9. Ticket Security
- Login required for ticket operations.
- Users cannot access other users' tickets by changing ticket IDs.
- Admin-only ticket management.
- CSRF protection on ticket forms.
- Input validation and length restrictions.
- Audit logging for ticket creation, replies, and status updates.
- Ticket message and reply content are not stored in audit descriptions.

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
Day-9/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── migrations/
│   └── versions/
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── users.html
│   ├── create_ticket.html
│   ├── my_tickets.html
│   ├── ticket_detail.html
│   ├── admin_tickets.html
│   └── admin_ticket_detail.html
│
├── tests/
│   └── test_app.py
│
└── .github/
    └── workflows/
        └── tests.yml
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/GANESH2119/veridantai-fullstack-internship.git
```

### 2. Navigate to Day-9

```bash
cd veridantai-fullstack-internship/Day-9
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
```

For production, configure a secure secret key and PostgreSQL database URL through the deployment platform's environment variables.

Never commit `.env`, passwords, secret keys, or database credentials.

### 7. Run Database Migrations

```bash
python -m flask db upgrade
```

### 8. Start the Application

```bash
python app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

## Database Migrations

Database schema changes are managed using Flask-Migrate.

Create a new migration:

```bash
python -m flask db migrate -m "Migration description"
```

Apply migrations:

```bash
python -m flask db upgrade
```

## Running Tests

Run the complete test suite:

```bash
python -m pytest -v
```

Run ticket-related tests:

```bash
python -m pytest tests/test_app.py -k "ticket" -v
```

### Latest Test Results

- Total tests: 87
- Passed: 87
- Failed: 0

All 87 tests passed during local verification.

## Continuous Integration

GitHub Actions is used to automatically execute the automated test suite.

The CI workflow validates application functionality and helps prevent regressions when changes are pushed to GitHub.

## Security Practices

- Password hashing.
- Role-based authorization.
- CSRF protection.
- Login attempt tracking and account lockout.
- Input validation.
- User-specific ticket access.
- Admin-only ticket operations.
- Audit logging without sensitive message content.
- Environment-based configuration.
- Protection against CSV formula injection.

## Deployment

The application is designed to support deployment using Render with PostgreSQL.

**Live Application:** https://veridantai-fullstack-internship.onrender.com

## Repository

**GitHub:** https://github.com/GANESH2119/veridantai-fullstack-internship

## Day-9 Deliverables

- Help Desk ticket database model and migration.
- Student ticket creation and tracking.
- Admin ticket management dashboard.
- Ticket replies and status updates.
- Ticket audit logging.
- Role-based access restrictions.
- Automated ticket tests.
- GitHub Actions CI integration.

---

**Project:** StudentHub  
**Assignment:** Day-9 – Help Desk & Ticket Management  
**Framework:** Flask  
**Testing:** Pytest