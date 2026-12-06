# MyUniversity — Project Analysis & Functional Map

> Django 4.0.8 · Python 3.8+ · SQLite · PythonAnywhere

---

## What Is This Project?

**MyUniversity** is a full-featured **University Learning Management System (LMS)** targeting Tunisian higher-education institutions. It digitizes the entire student academic lifecycle — from enrollment to grade transcripts — with role-based dashboards for four distinct user types.

---

## User Roles & Their Capabilities

| Role | What They Can Do |
|---|---|
| **Admin / Superuser** | Manage all users, programs, courses, sessions, semesters; post news; view analytics dashboard; generate PDF lists |
| **Lecturer** | Allocate courses to themselves, upload materials & videos, enter student scores, create quizzes, mark essay answers |
| **Student** | Self-enroll in courses, take quizzes, view grades, download registration form PDF |
| **Parent** | View linked student's profile information |

---

## Module Breakdown

### 1. `accounts` — User Management & Authentication

**What it does:**
- Provides a **custom `User` model** extending Django's `AbstractUser` with role flags (`is_student`, `is_lecturer`, `is_parent`, `is_dep_head`), gender, phone, address, and auto-resized profile picture (300×300 px).
- Supports **login by email OR username** (case-insensitive) via a custom authentication backend.
- On account creation, **auto-generates credentials** (student/lecturer ID + password) and sends an **async email** with those credentials.
- Exposes full **CRUD for lecturers and students** with filterable list views.
- Generates **PDF lists** of students and lecturers (via xhtml2pdf).
- Handles **course enrollment / drop** for students.
- Provides a **Parent** model that links a parent user to their child student.
- Includes role-based **access decorators**: `admin_required`, `lecturer_required`, `student_required`.
- Ships with **management commands** for seeding test data (20 lecturers, 20 students, programs, courses, allocations).

**Key models:** `User`, `Student`, `Parent`, `DepartmentHead`

**Notable endpoints:**
- `/accounts/register/` — Role-choice registration
- `/accounts/student/` — Student list (filterable by ID, name, email, program)
- `/accounts/lecturer/` — Lecturer list (filterable by username, name, email)
- `/accounts/student/<id>/edit/program/` — Change a student's program/level
- `/accounts/enroll/` — Student course enrollment
- `/accounts/drop/<pk>/` — Drop a course

---

### 2. `core` — System Administration & News

**What it does:**
- Manages **academic Sessions** (e.g. "2023/2024") and **Semesters** (First / Second / Third), one of which is always marked as current. All grade/course operations respect the current session/semester.
- Powers the **News & Events** board visible on the home page.
- Provides three distinct **dashboards**:
  - **Admin dashboard:** counts of users by gender, students per program, students by level, grade distribution across all courses, recent activity log.
  - **Lecturer dashboard:** lecturer-specific course list.
  - **Student dashboard:** enrolled courses, recent scores.
- Maintains an **ActivityLog** that auto-records changes to models (Course, Quiz, Upload, etc.) for auditing.

**Key models:** `Session`, `Semester`, `NewsAndEvents`, `ActivityLog`

**Notable endpoints:**
- `/` — Home (news feed)
- `/dashboard/` — Admin analytics dashboard
- `/session/` — Session CRUD
- `/semester/` — Semester CRUD

---

### 3. `course` — Programs, Courses, Allocations, Materials

**What it does:**
- Organizes academics into a **Program → Course** hierarchy. Each course carries a credit value, level (Bachelor/Master), year (1–6), semester, and an elective flag.
- Allows lecturers to **allocate courses to themselves** per session via `CourseAllocation`.
- Lets lecturers **upload course materials**: documents (PDF, DOCX, XLS, PPT, ZIP…) and videos (MP4, MKV, AVI…), validated by file extension.
- Department heads can manage **course offerings** via `CourseOffer`.
- Supports **bulk enrollment** of students into courses (admin) and **self-enrollment** (student).
- Auto-generates **slugs** for courses and videos.

**Key models:** `Program`, `Course`, `CourseAllocation`, `Upload`, `UploadVideo`, `CourseOffer`

**Notable endpoints:**
- `/programs/` — Program list with filter
- `/programs/<slug>/` — Program detail (lists its courses)
- `/programs/course/<slug>/` — Course detail (materials, videos, enrolled students)
- `/programs/course-allocation/` — Allocate courses to a lecturer
- `/programs/user-courses/` — Courses for current logged-in user
- `/programs/course/<pk>/upload/` — Upload file to course
- `/programs/course/<pk>/upload-video/` — Upload video to course

---

### 4. `quiz` — Assessment & Exam System

**What it does:**
- Lecturers create **Quizzes** tied to a course, categorized as *Assignment*, *Exam*, or *Practice*.
- Quizzes support:
  - **Random question order**
  - **Single-attempt** restriction
  - **Pass mark** (0–100%)
  - **Draft mode** (hidden from students)
  - **Exam paper mode** (answers stored for manual marking)
- Two question types:
  - **MCQuestion** — multiple choice with ordered or shuffled choices; auto-graded.
  - **EssayQuestion** — free text; requires manual marking by lecturer.
- Each student attempt creates a **Sitting** object tracking question order, answers (JSON), score, start/end time, and completion status.
- A **Progress** model stores cumulative scores per user across quizzes.
- Lecturers access a **marking interface** to grade essay answers and view all sittings.
- Auto-generated slugs for quizzes; uses `django-model-utils` InheritanceManager for polymorphic question retrieval.

**Key models:** `Quiz`, `Question`, `MCQuestion`, `EssayQuestion`, `Choice`, `Sitting`, `Progress`

**Notable endpoints:**
- `/quiz/<course_slug>/` — Quiz list for a course
- `/quiz/create/` — Create quiz
- `/quiz/<slug>/mcquestion/add/` — Add MC question with choices
- `/quiz/<slug>/take/` — Take a quiz (student)
- `/quiz/progress/` — Student quiz history
- `/quiz/marking/` — Lecturer marking list

---

### 5. `result` — Grading & Transcripts

**What it does:**
- Lecturers enter scores for each student via **TakenCourse**, which holds five grade components:
  - Assignment (out of 20), Mid-exam (out of 20), Quiz (out of 20), Attendance (out of 20), Final Exam (out of 20)
- The **total** and **letter grade** are auto-calculated on save using the Tunisian /20 scale:

  | Grade | Meaning | Total ≥ |
  |---|---|---|
  | TB | Très Bien | 16 |
  | B | Bien | 14 |
  | AB | Assez Bien | 12 |
  | P | Passable | 10 |
  | AJ | Ajourné (Fail) | < 10 |
  | NG | No Grade | — |

- A **weighted semester moyenne** (GPA) is computed from course credits and stored in `Result`.
- Generates two **PDF reports** via ReportLab:
  - **Result Sheet (Lecturer view):** table of all students' grades for a course, with pass/fail count and signature block.
  - **Course Registration Form (Student view):** university letterhead, student info, and enrolled courses by semester.

**Key models:** `TakenCourse`, `Result`

**Notable endpoints:**
- `/result/add-score/` — Lecturer selects course to score
- `/result/add-score/<course_pk>/` — Score entry form for all enrolled students
- `/result/grade-results/` — Student grade view (by course)
- `/result/assessment-results/` — Assessment breakdown
- `/result/result-sheet-pdf/<pk>/` — Download result sheet PDF
- `/result/course-registration-form/<pk>/` — Download registration form PDF

---

### 6. `search` — Global Search

**What it does:**
- A single search endpoint that queries **News/Events, Programs, Courses, and Quizzes** simultaneously.
- Results are paginated (20 per page) and grouped by type.
- Accessible via the navigation bar on all pages.

**Notable endpoint:** `/search/?q=<term>`

---

## Cross-Cutting Features

### Authentication & Security
- Email or username login
- Django CSRF protection
- Role-gated views via decorators
- Password reset via email (Django built-in)
- Auto-generated passwords for seeded accounts

### File Handling
- Profile pictures resized to 300×300 on upload (Pillow)
- Course files validated by extension whitelist
- Videos stored in `/media/course_videos/`
- Generated PDFs stored in `/media/result_sheet/` and `/media/registration_form/`

### Admin Interface
- Django JET theme with custom dashboard
- Enhanced admin displays for `User`, `TakenCourse` models

### Email Notifications
- Sent asynchronously via threading to avoid blocking requests
- Triggered on: new student account, new lecturer account
- Gmail SMTP (configured via `.env`)

### Data Seeding
- Full suite of `management commands` to populate the database with realistic test data

### Logging / Audit Trail
- `ActivityLog` model records changes across `Course`, `Quiz`, `Upload`, `UploadVideo`

---

## Technology Stack

| Layer | Technology |
|---|---|
| Framework | Django 4.0.8 |
| Language | Python 3.8+ |
| Database | SQLite (dev & production) |
| Frontend | Bootstrap 5 + Crispy Forms |
| Admin UI | Django JET Reboot |
| PDF generation | ReportLab, xhtml2pdf |
| Image processing | Pillow |
| Static files | WhiteNoise + CompressedManifestStaticFilesStorage |
| Filtering | django-filter |
| Deployment | PythonAnywhere (WSGI via gunicorn) |
| Email | Gmail SMTP (env-configured) |
| Code style | Black |

---

## What This Project CAN Do

- Register and manage students, lecturers, admins, and parents with role-based access
- Organize curricula into programs and multi-level courses
- Manage academic sessions and semesters with a single "current" marker
- Allocate courses to lecturers per session
- Let students self-enroll in or drop courses
- Upload and serve course documents and videos
- Create and administer multiple-choice and essay quizzes with automatic scoring
- Allow lecturers to manually mark essay questions
- Record five-component grades per student per course and auto-calculate totals and letter grades
- Compute weighted semester GPA by course credits
- Generate downloadable PDF result sheets (lecturer) and registration forms (student)
- Post news and events on a public home feed
- Run a site-wide search across news, programs, courses, and quizzes
- Send automated credential emails on account creation
- Maintain an audit log of content changes
- Seed the database with realistic test data via management commands
- Serve the application via WhiteNoise without a separate web server for static files
- Support deployment on PythonAnywhere with gunicorn

---

## What This Project CANNOT Do (Current Limitations)

### Academic Features
- **No real-time notifications** — no WebSockets, no in-app alerts for new grades or quiz results
- **No discussion forums or messaging** — no student-lecturer chat, no course forums
- **No assignment submission system** — students cannot upload homework; only lecturers upload materials
- **No plagiarism detection** or similarity checking
- **No video streaming** — videos are served as direct file downloads, not streamed
- **No attendance tracking UI** — attendance is just a score field; there is no per-session attendance register
- **No timetable / schedule module** — no class scheduling or calendar integration
- **No certificate generation** — no automated diploma or completion certificate
- **No prerequisite enforcement** — courses have no prerequisite chain logic
- **No grade appeal workflow** — students cannot formally dispute a grade

### Technical Limitations
- **SQLite in production** — not suitable for concurrent writes at scale; no PostgreSQL/MySQL setup
- **No REST API** — no Django REST Framework; the system is server-rendered HTML only; no mobile app support
- **No two-factor authentication**
- **No OAuth / social login** (Google, Microsoft, etc.)
- **No caching layer** — no Redis/Memcached; heavy dashboard queries run on every request
- **No background task queue** — emails are sent in a thread, but there is no Celery/RQ setup for heavier jobs
- **No automated tests** — no test suite (`factory-boy` is installed but no tests are written)
- **No multi-tenancy** — cannot host multiple universities; one institution per deployment
- **No internationalization (i18n)** — UI is in English; no translation support despite `jsi18n` being included
- **No GDPR / data privacy tools** — no data export or deletion workflow for users
- **No AWS S3 in use** — `django-storages[boto3]` is in requirements but not configured; all files are local
- **No CI/CD pipeline** — no GitHub Actions or deployment automation
- **Department Head role is partially implemented** — `DepartmentHead` model and `CourseOffer` exist but have limited view coverage

---

## Data Flow Summary

```
Admin creates Session + Semester (marks one as current)
  └─> Admin/Lecturer creates Programs
        └─> Lecturer creates Courses (linked to Program)
              └─> Lecturer allocates Courses to themselves (CourseAllocation)
                    └─> Students enroll in Courses (TakenCourse created)
                          ├─> Lecturer uploads Files/Videos to Course
                          ├─> Lecturer creates Quiz → Questions → Choices
                          │     └─> Student takes Quiz → Sitting → Score
                          └─> Lecturer enters Scores (assignment, mid, quiz, attendance, final)
                                └─> TakenCourse auto-calculates total, grade, comment
                                      └─> Result stores semester moyenne (weighted GPA)
                                            └─> Student downloads Registration Form / Result Sheet PDF
```

---

*Document generated: 2026-04-13*
