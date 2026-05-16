# Task Manager Project

A full-stack web application built with **FastAPI** that allows users to register, login, and manage their personal tasks. Each user has their own private task list with full CRUD operations.

---

## What This Project Does

- Users can **register** and **login** securely
- Passwords are hashed using **bcrypt** before storing
- Authentication is handled via **JWT tokens** stored in HTTP-only cookies
- Each logged-in user can **create, view, edit, and delete** their own tasks
- Tasks have a title, description, due date, and status (Pending / In Progress / Completed)
- Data is stored in a local **SQLite** database (`tasks.db`)

---

## Project Structure

```
task_manager_project/
│
├── main.py           # All FastAPI routes (auth + task CRUD)
├── auth.py           # Password hashing, JWT token creation & verification
├── models.py         # SQLAlchemy database models (User, Task)
├── database.py       # Database engine, session, and Base setup
├── tasks.db          # SQLite database (auto-created on first run)
│
└── templates/
    ├── login.html        # Login page
    ├── register.html     # Register page
    ├── dashboard.html    # Main task dashboard (create + list tasks)
    └── edit_task.html    # Edit existing task page
```

---

## Tech Stack

| Layer       | Technology                        |
|-------------|-----------------------------------|
| Backend     | FastAPI (Python)                  |
| Frontend    | Jinja2 HTML Templates             |
| Database    | SQLite via SQLAlchemy ORM         |
| Auth        | JWT (python-jose) + bcrypt (passlib) |
| Server      | Uvicorn (ASGI)                    |

---

## Project Flow

```
User visits /
    └── Redirects to /login

/register
    ├── Input: username, password
    ├── Hashes password with bcrypt
    ├── Saves User to DB
    └── Redirects to /login

/login
    ├── Input: username, password
    ├── Verifies password against hashed password in DB
    ├── Creates JWT token
    ├── Stores token in HTTP-only cookie
    └── Redirects to /dashboard

/dashboard  (protected)
    ├── Reads JWT from cookie → gets username
    ├── Fetches all tasks belonging to that user from DB
    ├── Displays task list
    └── Shows Create Task form

/tasks/create  (protected)
    ├── Input: title, description, due_date, status
    ├── Links task to logged-in user
    ├── Saves Task to DB
    └── Redirects to /dashboard

/tasks/edit/{task_id}  (protected)
    ├── GET  → loads existing task data into form
    ├── POST → Input: updated title, description, due_date, status
    ├── Updates task in DB
    └── Redirects to /dashboard

/tasks/delete/{task_id}  (protected)
    ├── Deletes task from DB
    └── Redirects to /dashboard

/logout
    ├── Deletes JWT cookie
    └── Redirects to /login
```

---

## Database Models

**User**
| Column            | Type    | Details              |
|-------------------|---------|----------------------|
| id                | Integer | Primary key          |
| username          | String  | Unique, indexed      |
| hashed_password   | String  | bcrypt hashed        |

**Task**
| Column      | Type    | Details                          |
|-------------|---------|----------------------------------|
| id          | Integer | Primary key                      |
| title       | String  |                                  |
| description | String  |                                  |
| due_date    | Date    | Format: YYYY-MM-DD               |
| status      | String  | pending / in-progress / completed |
| owner_id    | Integer | Foreign key → users.id           |

---

## Inputs & Outputs

| Page       | Input Fields                              | Output                        |
|------------|-------------------------------------------|-------------------------------|
| Register   | username, password                        | Account created → login page  |
| Login      | username, password                        | JWT cookie set → dashboard    |
| Dashboard  | title, description, due_date, status      | Task added to list            |
| Edit Task  | title, description, due_date, status      | Task updated in list          |
| Delete     | (click button)                            | Task removed from list        |
| Logout     | (click link)                              | Cookie cleared → login page   |

---

## How to Run

### Prerequisites
- Python 3.8+ installed
- PowerShell (Windows)

---

### Step 1 — Navigate to project folder
```powershell
cd "C:\Users\Rakesh Kumar\Downloads\task_manager_project"
```

### Step 2 — Create virtual environment
```powershell
py -m venv venv
```

### Step 3 — Activate virtual environment
```powershell
.\venv\Scripts\Activate.ps1
```

If you get a permissions error, run this first:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Step 4 — Install dependencies
```powershell
pip install fastapi uvicorn sqlalchemy "passlib[bcrypt]" python-jose jinja2 python-multipart bcrypt==4.0.1
```

> `bcrypt==4.0.1` is required — newer versions are incompatible with passlib

### Step 5 — Run the server
```powershell
uvicorn main:app --reload
```

### Step 6 — Open in browser
```
http://127.0.0.1:8000
```

---

## Common Issues & Fixes

### `Fatal error in launcher: Unable to create process`
Your venv has a broken/old path. Fix:
```powershell
deactivate
Remove-Item -Recurse -Force venv
py -m venv venv
.\venv\Scripts\Activate.ps1
```

### `AttributeError: module 'bcrypt' has no attribute '__about__'`
bcrypt version is too new. Fix:
```powershell
pip install bcrypt==4.0.1
```

### `ValueError: password cannot be longer than 72 bytes`
Old corrupted database. Fix:
```powershell
del tasks.db
```
Then restart the server and register a new account.

### `Activate.ps1 is not recognized`
Virtual environment was not created yet. Run Step 2 first.

---

## Notes

- `tasks.db` is auto-created on first run — no manual DB setup needed
- JWT tokens expire after **60 minutes** — user will be redirected to login after expiry
- Each user only sees their own tasks — data is isolated per user
- The app runs in **reload mode** (`--reload`) so any code changes auto-restart the server
