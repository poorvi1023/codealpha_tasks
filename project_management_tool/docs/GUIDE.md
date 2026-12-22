# Beginner guide

## How a page works
Browser asks for a URL → `urls.py` picks a function → the function in `views.py`
reads or saves data using `models.py` → a file in `templates/` becomes the page.

## The phases
| Phase | What and why | Files | How it works | Try it |
|---|---|---|---|---|
| 1. Setup | The project skeleton | `manage.py`, `config/` | `settings.py` lists the parts and the database | `python manage.py runserver` |
| 2. Login | Know who is using the site | `accounts/` | Django stores only a scrambled (hashed) password | Register, log out, log in |
| 3. Projects | Group work and people | `projects/` | A membership row links a user to a project | Create a project, add a second user |
| 4. Tasks | The actual work | `tasks/` | Each task points to a project and an assignee | Create and edit a task |
| 5. Dashboard and board | See progress | `dashboard.html`, `board.html` | The database counts tasks by status | Drag a card to Completed |
| 6. Comments | Talk about a task | `tasks/views.py`, `detail.html` | Each comment points to a task and author | Post a comment |
| 7. Testing | Catch mistakes | `projects/tests.py` | Tests use a temporary database | `python manage.py test` |

## Checks to do by hand
1. Register two users (use a private window for the second).
2. Before adding user 2, open user 1's project link as user 2: you should see "not found".
3. Add user 2, assign them a task, and comment from both accounts.
4. Stop the server (Ctrl+C), start it again: your data should still be there.
5. In Chrome press F12, then the phone icon, to check mobile and tablet sizes.

## Upload to GitHub
Create an empty repository on github.com (no README), then run inside this folder:
```bash
git init
git add .
git status          # db.sqlite3, venv and .secret_key must NOT be listed
git commit -m "CodeAlpha Task 3: project management tool"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPO.git
git push -u origin main
```

## Demo script (about 3 minutes)
Register → create a project → add a teammate → create two tasks with different
priorities → drag one to In Progress → comment on it → show the dashboard →
show that another user cannot open the project.

## If something goes wrong
| Message | Fix |
|---|---|
| `No module named django` | Activate the virtual environment, then `pip install -r requirements.txt` |
| `no such table` | `python manage.py migrate` |
| Port already in use | `python manage.py runserver 8001` |
| `python` not found on Windows | Use `py` instead |
