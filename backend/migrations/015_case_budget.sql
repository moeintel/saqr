CREATE TABLE budget_reservations (
    id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL REFERENCES cases(id),
    operation_key TEXT NOT NULL,
    kind TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('reserved','settled','uncertain','overrun')),
    reserved_aed TEXT NOT NULL,
    charged_aed TEXT NOT NULL,
    created_at TEXT NOT NULL,
    settled_at TEXT,
    UNIQUE(case_id,operation_key)
);
ALTER TABLE model_calls ADD COLUMN budget_reservation_id TEXT REFERENCES budget_reservations(id);
ALTER TABLE research_actions ADD COLUMN budget_reservation_id TEXT REFERENCES budget_reservations(id);
