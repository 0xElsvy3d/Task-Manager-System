# Task-Manager-System
### This is a web project for our practical exam for web app development course at O6U  

#### A small task manager built as a course project. You create an account, log in, and add, edit and follow your tasks until they are done.

## Features

- Register a new account, log in and log out.
- Add a task with a title, description, priority (Low / Medium / High) and a deadline.
- Edit any task, and delete it with an "Are you sure?" confirmation.
- Mark a task as completed, which records the completion time.
- An overdue mark on any task whose deadline has passed.
- A progress percentage for every task.
- Search, filter and sort on the tasks page.
- Every user sees only their own tasks.

## Tech stack

| Part | Technology |
|---|---|
| Server | Python + Flask |
| Database | SQLite (a single file, `tasks.db`) |
| Pages | HTML + CSS + JavaScript |

## Get the project

**Windows or Linux, without Git**

1. Open the repository page and click the green **Code** button, then **Download ZIP**.
2. Unzip the file: on Windows right-click it and choose **Extract All**; on Linux run `unzip Task-Manager-System-main.zip`.
3. Open a terminal in the folder that contains `app.py`.

**With Git (Windows or Linux)**

```
git clone https://github.com/0xElsvy3d/Task-Manager-System.git
cd Task-Manager-System
```

## Requirements

- Python 3 installed on your machine.
- Internet once, to install Flask.

## How to run

1. Open the `TaskManager` folder in VS Code.
2. Open a Terminal inside VS Code (Terminal, then New Terminal).
3. Install Flask, once:

```
pip install flask
```

4. Start the site:

```
python app.py
```

5. Open this address in your browser:

```
http://127.0.0.1:5000
```

6. To stop the site, press `Ctrl + C` in the terminal.

On the first run the database file `tasks.db` is created automatically; there is nothing to set up by hand.

## Project structure

```
TaskManager/
├── app.py              the server: all routes, logic and database access
├── schema.sql          the database design (tables users and tasks)
├── requirements.txt    the library we install (flask)
├── verify_db.py        a small script that prints what is stored in the database
├── tasks.db            the database file (created on the first run)
├── templates/          HTML pages
│   ├── base.html       the shared frame: menu and messages
│   ├── register.html   the register page
│   ├── login.html      the login page
│   ├── dashboard.html  the main page: tasks, search and filters
│   ├── task_form.html  the add / edit form
│   └── task_details.html  a single task
└── static/
    ├── style.css       colours and layout
    └── main.js         the "Are you sure?" question before delete
```

## Database

- The database is one file, `tasks.db`, sitting right next to `app.py`.
- It is created automatically on the first run from `schema.sql`.
- It has two tables: `users` and `tasks`, and every task belongs to its owner through `user_id`.
- Passwords are stored hashed, not as plain text.
- If you delete the file, all the data is gone and the site starts from scratch.

## How to check everything works

1. Create an account on the Register page.
2. Log in with it.
3. Click Add Task and add a task with a deadline soon.
4. It appears on the main page with its priority and progress.
5. Mark it as completed: the progress becomes 100% and the completion time is recorded.
6. To see the stored data itself, run this in a second terminal:

```
python verify_db.py
```

It prints the database path and every row in the `users` and `tasks` tables.

## Notes

- The project is deliberately simple: the whole server is one file, `app.py`, and the code is commented throughout.
- The site runs only on your machine at `127.0.0.1`; it is not published on the internet.
