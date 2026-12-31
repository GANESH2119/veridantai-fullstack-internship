# StudentHub - Database ER Diagram

```mermaid
erDiagram
    STUDENT ||--o{ ENROLMENT : has
    COURSE ||--o{ ENROLMENT : contains

    STUDENT {
        int id PK
        string name
        string email
        string college
        string branch
        datetime created_at
    }

    COURSE {
        int id PK
        string name UK
        string description
        string instructor
        string duration
        datetime created_at
    }

    ENROLMENT {
        int id PK
        int student_id FK
        int course_id FK
        datetime enrolled_at
    }
```

## Relationships

- One student can enrol in multiple courses.
- One course can have multiple students.
- Enrolment connects Student and Course.
- Duplicate student-course enrolments are prevented.
- Foreign keys maintain referential integrity.
