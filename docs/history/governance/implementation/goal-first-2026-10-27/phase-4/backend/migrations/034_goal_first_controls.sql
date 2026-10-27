-- Pause/resume is a monotonic publication boundary, including a rapid round trip.
ALTER TABLE working_briefs ADD COLUMN control_version INTEGER NOT NULL DEFAULT 1;
