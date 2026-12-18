-- Local condition reviews are separate from offers, purchasing decisions and the academic registry.
CREATE TABLE quote_condition_reviews (
    case_id TEXT NOT NULL REFERENCES cases(id),
    first_id TEXT NOT NULL REFERENCES agent_analyses(id),
    second_id TEXT NOT NULL REFERENCES agent_analyses(id),
    version INTEGER NOT NULL CHECK(version > 0),
    binding TEXT NOT NULL,
    stage TEXT NOT NULL CHECK(stage IN ('labels','reference','matching','scored')),
    body_json TEXT NOT NULL CHECK(json_valid(body_json)),
    actor_id TEXT NOT NULL REFERENCES principals(id),
    created_at TEXT NOT NULL,
    PRIMARY KEY(case_id, first_id, second_id, version),
    CHECK(first_id <> second_id)
);
CREATE TRIGGER quote_condition_reviews_no_update BEFORE UPDATE ON quote_condition_reviews
BEGIN SELECT RAISE(ABORT, 'Condition reviews are append-only'); END;
CREATE TRIGGER quote_condition_reviews_no_delete BEFORE DELETE ON quote_condition_reviews
BEGIN SELECT RAISE(ABORT, 'Condition reviews are append-only'); END;
