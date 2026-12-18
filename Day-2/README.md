StudentHub – Student Registration & Management System

1. Project Overview

StudentHub is a web-based Student Registration and Management System developed using Python Flask and SQLite. It provides a simple and professional interface to manage student information efficiently.

The application supports CRUD operations (Create, Read, Update, Delete), allowing users to register, view, search, update, and delete student records.

2. Technologies Used

- Frontend: HTML5, CSS3, JavaScript
- Backend: Python, Flask
- Database: SQLite
- Templating Engine: Jinja2
- Version Control: Git and GitHub
- API Testing: PowerShell REST API requests

3. Project Structure

veridantai-task2/
│
├── app.py
├── requirements.txt
├── README.md
│
├── instance/
│   └── students.db
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
│
└── templates/
    ├── base.html
    ├── index.html
    ├── add_student.html
    └── edit_student.html

4. Database Design

The application uses SQLite to store student information.

Students Table

Field| Description
id| Unique student ID
name| Student name
email| Student email address
college| College name
branch| Academic branch
created_at| Registration timestamp

5. Key Features

Student Registration

- Register new students.
- Validate required input fields.
- Check email format.
- Display success and error messages.

Student Dashboard

- Display registered student records.
- View student details in a structured table.
- Display total student count.

Search Students

- Search student records by name.
- Display matching results.

Update Student

- Edit existing student information.
- Save updated records in the database.

Delete Student

- Delete unwanted student records.
- Provide confirmation before deletion.

6. REST API Endpoints

Method| Endpoint| Description
GET| "/api/students"| Retrieve all students in JSON format
POST| "/api/students"| Register a student using JSON data

Sample POST Request

{
  "name": "Ganesh Pudi",
  "email": "ganesh.api@gmail.com",
  "college": "JNTU",
  "branch": "CSE"
}

API Testing

GET request:

Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/students" -Method GET

POST request:

$body = @{
    name = "Ganesh Pudi"
    email = "ganesh.api@gmail.com"
    college = "JNTU"
    branch = "CSE"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/students" -Method POST -ContentType "application/json" -Body $body

7. Installation and Setup

Prerequisites

- Python 3.x
- Visual Studio Code
- Git

Step 1: Install Dependencies

pip install -r requirements.txt

Step 2: Run the Application

python app.py

Step 3: Open in Browser

http://127.0.0.1:5000

8. Database Management

SQLite stores student records locally. The database is initialized by the Flask application and updated whenever student information is added, edited, or deleted.

9. User Interface

The application uses a shared Jinja2 base template for consistent navigation and page layouts. CSS and JavaScript are maintained separately to improve code organization and maintainability.

10. Learning Outcomes

- Developed a Flask-based web application.
- Integrated SQLite database operations.
- Implemented CRUD functionality.
- Created and tested REST API endpoints.
- Used Jinja2 templates for dynamic web pages.
- Practiced Git-based version control.
- Improved frontend design and responsive layout skills.

11. Conclusion

StudentHub demonstrates the practical implementation of full-stack web development concepts using Flask, SQLite, HTML, CSS, and JavaScript. The project provides an organized approach to student record management and demonstrates database integration, REST API development, and frontend-backend communication.

12. Github

 https://github.com/GANESH2119/veridantai-fullstack-internship

Project: Day 2 – Student Registration App (CRUD)
Internship: Veridantai Full Stack Internship
Developer: Ganesh Pudi
