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

A minimalistic, monochrome Kanban board application built with **Python**, **Django**, **Tailwind CSS**, and **Marked.js**.

![Python](https://img.shields.io/badge/Python-3.12+-black?style=flat-square&logo=python)
![Django](https://img.shields.io/badge/Django-5.x-black?style=flat-square&logo=django)
![UI](https://img.shields.io/badge/Theme-Monochrome%20B%26W-black?style=flat-square)

---

## Features

- 🖤 **Minimalist Monochrome Theme**: Ultra-clean white background & black text visual design.
- 🔄 **HTML5 Drag-and-Drop**: Effortlessly drag task cards between columns with instant backend persistence.
- 📝 **Markdown Support**: Full Markdown editing in description fields (`**bold**`, `*italic*`, `` `code` ``, `- lists`, `[links](url)`) rendered cleanly when viewing cards.
- 🏷️ **Task Priorities**: Assign `High`, `Medium`, or `Low` priority badges to organize tasks.
- ⚡ **Asynchronous Updates**: Seamless create, update, move, and delete actions using Fetch API and CSRF protection.
- 💾 **Persistent Storage**: Uses SQLite database storage so cards remain saved across sessions.
- 🛠️ **Django Admin Integration**: Included column and task models ready for standard Django admin management.
- 🧪 **Automated Test Suite**: Full test coverage for core models and API endpoints.

---

## Tech Stack

- **Backend**: Python 3.12+, Django 5.2+
- **Frontend**: HTML5, Tailwind CSS (via CDN), Marked.js (for Markdown parsing), Vanilla JavaScript
- **Database**: SQLite3

---

## Getting Started

### Prerequisites

- Python 3.12 or later installed on your system.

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
│   ├── templates/kanban/  # HTML templates (base.html, board.html)
│   ├── admin.py           # Admin interface configuration
│   ├── models.py          # Column and Task models
│   ├── tests.py           # Unit test suite
│   ├── urls.py            # App URL routes
│   └── views.py           # Kanban views and API endpoints
├── kanban_project/        # Django project configuration
│   ├── settings.py        # Project settings
│   └── urls.py            # Root URL routing
├── db.sqlite3             # SQLite database
├── manage.py              # Django management script
├── requirements.txt       # Python dependencies
└── README.md              # Project documentation
```

---

## Running Tests

To execute the automated unit test suite:

```bash
python manage.py test kanban
```

---

## License

This project is open-source and available under the [MIT License](LICENSE).
