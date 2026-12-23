$lines = @(

'# StudentHub - Database ER Diagram',

'',

'```mermaid',

'erDiagram',

'    STUDENT ||--o{ ENROLMENT : has',

'    COURSE ||--o{ ENROLMENT : contains',

'',

'    STUDENT {',

'        int id PK',

'        string name',

'        string email',

'        string college',

'        string branch',

'        datetime created\_at',

'    }',

'',

'    COURSE {',

'        int id PK',

'        string name UK',

'        string description',

'        string instructor',

'        string duration',

'        datetime created\_at',

'    }',

'',

'    ENROLMENT {',

'        int id PK',

'        int student\_id FK',

'        int course\_id FK',

'        datetime enrolled\_at',

'    }',

'```',

'',

'## Relationships',

'- One student can enrol in multiple courses.',

'- One course can have multiple students.',

'- Enrolment connects Student and Course.',

'- Duplicate enrolments are prevented.'

)



Set-Content -Path .\\docs\\ER-Diagram.md -Value $lines -Encoding utf8



Write-Host "ER Diagram file created successfully!" -ForegroundColor Green

