-- schema.sql : the DATABASE design (SRS section 6).
-- It is run automatically the first time you start the app.
-- Two tables: users and tasks. One user has many tasks.

CREATE TABLE IF NOT EXISTS users (
    user_id    INTEGER PRIMARY KEY AUTOINCREMENT,   -- unique number, given automatically
    name       TEXT NOT NULL,                        -- full name
    email      TEXT NOT NULL UNIQUE,                 -- UNIQUE = same email cannot register twice (BR-1)
    password   TEXT NOT NULL,                        -- stored HASHED, never as plain text (BR-2)
    created_at TEXT NOT NULL                         -- when the account was created
);

CREATE TABLE IF NOT EXISTS tasks (
    task_id      INTEGER PRIMARY KEY AUTOINCREMENT,  -- unique number, given automatically
    user_id      INTEGER NOT NULL,                   -- the owner of the task
    title        TEXT NOT NULL,                      -- required
    description  TEXT,                               -- optional
    priority     TEXT NOT NULL DEFAULT 'Medium',     -- Low / Medium / High
    deadline     TEXT,                               -- date like 2026-12-31 (optional)
    status       TEXT NOT NULL DEFAULT 'To Do',      -- To Do / In Progress / Completed
    created_at   TEXT NOT NULL,                      -- when the task was created
    completed_at TEXT,                               -- empty until the task is completed
    FOREIGN KEY (user_id) REFERENCES users (user_id)
);
