ALTER TABLE repair_forecasts ADD COLUMN invalidated_at timestamptz;
ALTER TABLE repair_forecasts ADD COLUMN sample_revision bigint NOT NULL DEFAULT 0;
CREATE TABLE reference_generations (
    kind text PRIMARY KEY CHECK(kind IN('fender','rack','lamp_mount')),
    revision bigint NOT NULL DEFAULT 0
);
INSERT INTO reference_generations(kind) VALUES ('fender'),('rack'),('lamp_mount');
