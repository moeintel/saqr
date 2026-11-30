CREATE TABLE product_revisions (
    id TEXT NOT NULL,
    version INTEGER NOT NULL CHECK(version > 0),
    case_id TEXT NOT NULL REFERENCES cases(id),
    body_json TEXT NOT NULL,
    source_digest TEXT NOT NULL,
    reviewed_by TEXT NOT NULL REFERENCES principals(id),
    request_key TEXT NOT NULL,
    payload_digest TEXT NOT NULL,
    created_at TEXT NOT NULL,
    PRIMARY KEY (id, version),
    UNIQUE (case_id, reviewed_by, request_key)
);
CREATE INDEX product_revision_case ON product_revisions(case_id, id, version);
CREATE TABLE price_observations (
    id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL REFERENCES cases(id),
    product_id TEXT NOT NULL,
    product_version INTEGER NOT NULL,
    stage TEXT NOT NULL CHECK(stage IN ('benchmark','quoted','negotiated','contracted','paid')),
    replaces_id TEXT UNIQUE REFERENCES price_observations(id),
    body_json TEXT NOT NULL,
    source_digest TEXT NOT NULL,
    reviewed_by TEXT NOT NULL REFERENCES principals(id),
    request_key TEXT NOT NULL,
    payload_digest TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (product_id, product_version) REFERENCES product_revisions(id, version),
    UNIQUE (case_id, reviewed_by, request_key)
);
CREATE INDEX price_observation_case ON price_observations(case_id, product_id, product_version);
CREATE TRIGGER product_revision_no_update BEFORE UPDATE ON product_revisions BEGIN SELECT RAISE(ABORT, 'Product history is append-only'); END;
CREATE TRIGGER product_revision_no_delete BEFORE DELETE ON product_revisions BEGIN SELECT RAISE(ABORT, 'Product history is append-only'); END;
CREATE TRIGGER price_observation_no_update BEFORE UPDATE ON price_observations BEGIN SELECT RAISE(ABORT, 'Price history is append-only'); END;
CREATE TRIGGER price_observation_no_delete BEFORE DELETE ON price_observations BEGIN SELECT RAISE(ABORT, 'Price history is append-only'); END;
