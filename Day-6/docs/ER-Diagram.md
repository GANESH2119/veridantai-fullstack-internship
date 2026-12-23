\# StudentHub - Database ER Diagram



```mermaid

erDiagram

&#x20;   STUDENT ||--o{ ENROLMENT : has

&#x20;   COURSE ||--o{ ENROLMENT : contains



&#x20;   STUDENT {

&#x20;       int id PK

&#x20;       string name

&#x20;       string email

&#x20;       string college

&#x20;       string branch

&#x20;       datetime created\_at

&#x20;   }



&#x20;   COURSE {

&#x20;       int id PK

&#x20;       string name UK

&#x20;       string description

&#x20;       string instructor

&#x20;       string duration

&#x20;       datetime created\_at

&#x20;   }



&#x20;   ENROLMENT {

&#x20;       int id PK

&#x20;       int student\_id FK

&#x20;       int course\_id FK

&#x20;       datetime enrolled\_at

&#x20;   }

```



\## Relationships



\- One student can enrol in multiple courses.

\- One course can have multiple students.

\- Enrolment connects Student and Course.

\- Duplicate student-course enrolments are prevented.

\- Foreign keys maintain referential integrity.

