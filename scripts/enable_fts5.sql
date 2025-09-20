-- Enable FTS5 full-text search for tasks table
-- Run this script manually to enable FTS5 functionality:
-- sqlite3 database.db ".read scripts/enable_fts5.sql"

-- Enable trusted schema (required for FTS5 with triggers)
PRAGMA trusted_schema=ON;

-- Create FTS5 virtual table for full-text search
CREATE VIRTUAL TABLE IF NOT EXISTS tasks_fts USING fts5(
    task_id UNINDEXED,
    title,
    description,
    category
);

-- Create triggers to keep FTS5 table synchronized with tasks table
CREATE TRIGGER IF NOT EXISTS tasks_fts_insert AFTER INSERT ON tasks
BEGIN
    INSERT INTO tasks_fts(task_id, title, description, category)
    VALUES (NEW.id, NEW.title, COALESCE(NEW.description, ''), NEW.category);
END;

CREATE TRIGGER IF NOT EXISTS tasks_fts_delete AFTER DELETE ON tasks
BEGIN
    DELETE FROM tasks_fts WHERE task_id = OLD.id;
END;

CREATE TRIGGER IF NOT EXISTS tasks_fts_update AFTER UPDATE ON tasks
BEGIN
    UPDATE tasks_fts SET
        title = NEW.title,
        description = COALESCE(NEW.description, ''),
        category = NEW.category
    WHERE task_id = NEW.id;
END;

-- Populate FTS5 table with existing data
INSERT INTO tasks_fts(task_id, title, description, category)
SELECT id, title, COALESCE(description, ''), category
FROM tasks;

-- Test FTS5 search (example):
-- SELECT task_id FROM tasks_fts WHERE tasks_fts MATCH 'development';