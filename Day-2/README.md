# StudentHub – Student Management System

A web-based Student Management System developed using Python Flask, HTML, CSS, JavaScript, and SQLite. The application provides user authentication and student record management through a simple and user-friendly interface.

## Project Information

| Detail | Information |
|---|---|
| Project Name | StudentHub |
| Developer | Ganesh Pudi |
| Internship | Full Stack Web Development Internship |
| Programming Language | Python |
| Backend Framework | Flask |
| Database | SQLite |
| Testing Framework | Pytest |
| Version Control | Git & GitHub |

## GitHub Repository

**Repository Link:**

https://github.com/GANESH2119/veridantai-fullstack-internship

## Technologies Used

- Python
- Flask
- HTML5
- CSS3
- JavaScript
- SQLite
- REST API
- Pytest
- Git
- GitHub

## Features

### User Authentication
- User Registration
- User Login
- Session Management
- Logout Functionality
- Protected Dashboard

### Student Management
- Add New Students
- View Student Records
- Edit Student Information
- Delete Student Records
- Search Student Records
- Pagination
- Student Creation Date and Time Tracking

### API Functionality
- Retrieve Student Records
- Create Student Records
- Input Validation
- Authentication-Based API Access Control

### Testing
- Automated API Testing
- Invalid Email Validation
- Authentication Testing
- Login Validation

## Project Structure

```text
veridantai-fullstack-internship/
│
├── Day-1/
│
├── Day-2/
│   ├── app.py
│   ├── requirements.txt
│   ├── templates/
│   ├── static/
│   └── tests/
│       └── test_app.py
│
├── SELF-ASSESSMENT.md
├── DAILY-STANDUP.md
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/GANESH2119/veridantai-fullstack-internship.git
```

### 2. Navigate to Day-2

```bash
cd veridantai-fullstack-internship/Day-2
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
python app.py
```

Open the local URL displayed in the terminal.

## Automated Testing

Run the following command:

```bash
pytest -v
```

### Test Results

| Test Case | Status |
|---|---|
| Get Students API | PASSED |
| Create Student API Success | PASSED |
| Create Student Invalid Email | PASSED |
| Create Student Unauthenticated | PASSED |
| Login Wrong Password | PASSED |

**Testing Summary:**

- Total Tests: 5
- Passed: 5
- Failed: 0
- Success Rate: 100%
- Execution Time: 1.67 seconds

## Application Screenshots

The following screenshots demonstrate the main functionalities of StudentHub.

### 1. Registration Page

<img width="1917" height="1010" alt="Screenshot 2026-12-17 205641" src="https://github.com/user-attachments/assets/30821cc9-2c83-46eb-9acd-d3e186abfbc3" />


### 2. Login Page

<img width="1917" height="1015" alt="Screenshot 2026-12-18 213639" src="https://github.com/user-attachments/assets/8a394273-e0f6-4a1a-a4d5-1343b0e6af93" />


### 3. Student Dashboard

<img width="1917" height="1016" alt="Screenshot 2026-12-18 213234" src="https://github.com/user-attachments/assets/cded2949-336d-42b1-b95e-8688be73a673" />


### 4. Student List Page

<img width="1917" height="1015" alt="Screenshot 2026-12-18 213256" src="https://github.com/user-attachments/assets/5a3dc6c4-94e3-4c55-8a36-44a0407cd810" />



### 5. Add Student Page

<img width="1917" height="1012" alt="Screenshot 2026-12-18 220609" src="https://github.com/user-attachments/assets/dea41165-e2c8-4343-a258-faa6b5ad3a33" />


### 6. Edit Student Page

<img width="1917" height="1013" alt="Screenshot 2026-12-17 205748" src="https://github.com/user-attachments/assets/d86a662f-bd48-4ad8-84d6-b6d00c488ed4" />




## Learning Outcomes

Through this project, I gained practical experience in:

- Python backend development.
- Flask web application development.
- Frontend and backend integration.
- Database management using SQLite.
- REST API development.
- CRUD operations.
- User authentication and validation.
- Automated testing using Pytest.
- Version control using Git and GitHub.

## Developer

**Ganesh Pudi**

Full Stack Web Development Intern

GitHub: https://github.com/GANESH2119/veridantai-fullstack-internship.git

## Conclusion

StudentHub demonstrates the practical implementation of full-stack web development concepts, including user authentication, student record management, database operations, REST APIs, and automated testing.

The project helped strengthen my technical knowledge and practical software development skills.
