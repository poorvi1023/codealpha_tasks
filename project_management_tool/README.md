# TaskFlow: Project Management Website

CodeAlpha Full Stack Development Internship, Task 3. A Trello-style website for teams.

## Features
- Register, log in, log out, edit your profile
- Create, edit, delete (with confirmation) and search projects
- Add and remove project members
- Tasks with assignee, description, priority, deadline and status
- Kanban board (To Do, In Progress, Completed) with drag and drop and filters
- Comments on tasks with author and time
- Dashboard with totals, progress, recent projects and upcoming deadlines

## Technology
HTML5, CSS3, JavaScript, Python, Django 5.2, SQLite, Django ORM. Needs Python 3.10 or newer.

## Run it
```bash
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```
Open http://127.0.0.1:8000/ and register.

Optional admin account: `python manage.py createsuperuser`, then open `/admin/`.

## Test it
```bash
python manage.py test
```

## Who can do what
| Action | Owner | Member | Other users |
|---|---|---|---|
| View project, add or edit tasks, comment | Yes | Yes | No |
| Edit or delete project, manage members | Yes | No | No |
| Delete a task | Yes | Only tasks they created | No |

## Settings (environment variables)
| Name | Use |
|---|---|
| `DJANGO_SECRET_KEY` | Required when debug is off |
| `DJANGO_DEBUG` | `0` on a real server (default `1`) |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated host names |
| `DJANGO_TIME_ZONE` | Default `Asia/Kolkata` |

These settings are for running on your own computer. Putting it online also needs a web server and static file hosting.

## Screenshots
Add your own after running the website: save them in `docs/` and link them here,
for example `![Dashboard](docs/dashboard.png)`.
