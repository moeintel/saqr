-- Append-only buyer context; a statement is not an executable permission.
CREATE TABLE working_statements (
    id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL REFERENCES working_briefs(case_id),
    body TEXT NOT NULL,
    created_by TEXT NOT NULL,
    created_at TEXT NOT NULL
);
