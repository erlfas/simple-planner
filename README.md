```text
   _____ _                 _         _____  _                                
  / ____(_)               | |       |  __ \| |                               
 | (___  _ _ __ ___  _ __ | | ___   | |__) | | __ _ _ __  _ __   ___ _ __    
  \___ \| | '_ ` _ \| '_ \| |/ _ \  |  ___/| |/ _` | '_ \| '_ \ / _ \ '__|   
  ____) | | | | | | | |_) | |  __/  | |    | | (_| | | | | | | |  __/ |      
 |_____/|_|_| |_| |_| .__/|_|\___|  |_|    |_|\__,_|_| |_|_| |_|\___|_|      
                    | |                                                      
                    |_|                                                      
```

# Simple planner 📋

A minimalistic, monochrome Kanban board application built with **Python**, **Django**, **PostgreSQL / SQLite**, **Tailwind CSS**, and **Marked.js**.

![Python](https://img.shields.io/badge/Python-3.12+-black?style=flat-square&logo=python)
![Django](https://img.shields.io/badge/Django-5.x-black?style=flat-square&logo=django)
![Database](https://img.shields.io/badge/Database-PostgreSQL%20(Default)%20%7C%20SQLite-black?style=flat-square&logo=postgresql)
![Theme](https://img.shields.io/badge/Theme-Monochrome%20B%26W-black?style=flat-square)
![Auth](https://img.shields.io/badge/Auth-Protected-black?style=flat-square)

---

## Features

- 🐘 **PostgreSQL by Default & Dynamic Database Switching**: Defaults to PostgreSQL with environment-based configuration and effortless fallback to SQLite.
- 🔒 **User Authentication & Authorization**: Only logged-in users can access the board. Includes `/register/` (with username & email fields), `/login/` (supporting login via username OR email), and `/logout/`.
- 👤 **Account Details Page (`/account/`)**: Dedicated dashboard showing user statistics (tasks & columns count), registered email, account info, and password update form.
- 🛡️ **Private Boards**: Per-user column and task data isolation.
- 🖤 **Minimalist Monochrome Theme**: Ultra-clean white background & black text visual design.
- 🔄 **HTML5 Drag-and-Drop**: Effortlessly drag task cards between columns with instant backend persistence.
- 📝 **Markdown Support**: Full Markdown editing in description fields (`**bold**`, `*italic*`, `` `code` ``, `- lists`, `[links](url)`) with DOMPurify sanitization.
- ↕️ **Expandable Task Editor**: Toggle full-size modal view for writing long Markdown documentation.
- 🏷️ **Task Priorities**: Assign `High`, `Medium`, or `Low` priority badges to organize tasks.
- 🧪 **Automated Test Suite**: Full test coverage for models, authentication, email registration, dual login, password updates, and user data isolation.

---

## Tech Stack

- **Backend**: Python 3.12+, Django 5.2+
- **Database**: PostgreSQL (Default via `psycopg 3`), SQLite (Optional fallback)
- **Frontend**: HTML5, Tailwind CSS (via CDN), Marked.js, DOMPurify, Vanilla JavaScript

---

## Database Configuration

Simple planner uses **PostgreSQL by default**. You can configure connection parameters via environment variables:

| Environment Variable | Default Value | Description |
| :--- | :--- | :--- |
| `DB_NAME` | `simple_planner` | PostgreSQL database name |
| `DB_USER` | `postgres` | PostgreSQL username |
| `DB_PASSWORD` | `postgres` | PostgreSQL password |
| `DB_HOST` | `localhost` | PostgreSQL host |
| `DB_PORT` | `5432` | PostgreSQL port |
| `USE_SQLITE` | `false` | Set to `true` to use SQLite instead of Postgres |

### Switching to SQLite

If you want to run locally with SQLite without a PostgreSQL instance:

```powershell
# PowerShell
$env:USE_SQLITE="true"; python manage.py runserver

# Linux/macOS
USE_SQLITE=true python manage.py runserver
```

---

## Getting Started

### Prerequisites

- Python 3.12 or later installed on your system.
- PostgreSQL database instance running (or use `USE_SQLITE=true`).

### Installation

1. **Clone the repository** (or navigate to the project root):
   ```bash
   cd charming-raman
   ```

2. **Create and activate a virtual environment**:
   ```bash
   # On Windows
   python -m venv .venv
   .venv\Scripts\activate

   # On macOS/Linux
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply database migrations**:
   ```bash
   python manage.py migrate
   ```

5. **(Optional) Create a superuser for Django Admin**:
   ```bash
   python manage.py createsuperuser
   ```

---

## Running the Application

Start the Django development server:

```bash
python manage.py runserver
```

Open your browser and navigate to:
👉 **`http://127.0.0.1:8000/`**

---

## Project Structure

```text
├── kanban/
│   ├── migrations/        # Database migrations
│   ├── templates/kanban/  # HTML templates (base.html, board.html, login.html, register.html, account.html)
│   ├── admin.py           # Admin interface configuration
│   ├── apps.py            # AppConfig with startup database logging
│   ├── forms.py           # RegisterForm and LoginForm (Username/Email auth)
│   ├── models.py          # Column and Task models
│   ├── tests.py           # Unit test suite
│   ├── urls.py            # App URL routes
│   └── views.py           # Kanban & Auth views (board, login, register, account, task API)
├── kanban_project/        # Django project configuration
│   ├── settings.py        # Project settings (Dynamic Postgres/SQLite database config)
│   └── urls.py            # Root URL routing
├── db.sqlite3             # SQLite database (when SQLite is enabled)
├── manage.py              # Django management script
├── requirements.txt       # Python dependencies (Django, psycopg)
├── .gitignore             # Git ignore rules
└── README.md              # Project documentation
```

---

## Running Tests

To execute the automated unit test suite:

```bash
# Run with SQLite test engine
$env:USE_SQLITE="true"; python manage.py test kanban
```

---

## Production Deployment

For complete instructions on deploying to an **Ubuntu 22.04 LTS VPS** with Gunicorn, Nginx, PostgreSQL, and Let's Encrypt SSL, check out the [DEPLOYMENT.md](DEPLOYMENT.md) guide.

---

## License

This project is open-source and available under the [MIT License](LICENSE).

