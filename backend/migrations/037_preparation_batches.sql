-- Staged packets never grant buyer confirmation or document coverage.
CREATE TABLE sourcing_preparation_batches (
    id TEXT PRIMARY KEY,
    preparation_id TEXT NOT NULL REFERENCES sourcing_preparations(id),
    ordinal INTEGER NOT NULL CHECK(ordinal >= 1),
    context_json TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('planned','running','accepted','failed')),
    result_json TEXT,
    error TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(preparation_id, ordinal)
);
