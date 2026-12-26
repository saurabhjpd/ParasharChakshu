-- Install only in the separate benchmark database. Roles must already exist.
BEGIN;
DO $$ BEGIN
IF current_database() <> 'parashar_validation_v62' THEN RAISE EXCEPTION 'Wrong database'; END IF;
END $$;
SET LOCAL ROLE pc_v62_owner;
CREATE SCHEMA IF NOT EXISTS validation;
REVOKE ALL ON SCHEMA validation FROM PUBLIC;
CREATE TABLE IF NOT EXISTS validation.cases(
case_id text PRIMARY KEY, group_id text NOT NULL, local_time timestamp NOT NULL,
latitude double precision NOT NULL CHECK(latitude BETWEEN -90 AND 90),
longitude double precision NOT NULL CHECK(longitude BETWEEN -180 AND 180),
zone text NOT NULL, gender text NOT NULL, time_uncertainty_minutes int NOT NULL,
source_payload jsonb NOT NULL, audit jsonb NOT NULL);
CREATE TABLE IF NOT EXISTS validation.observations(
observation_id text PRIMARY KEY,case_id text NOT NULL REFERENCES validation.cases,
event_code text NOT NULL,year integer NOT NULL, outcome text NOT NULL CHECK(outcome IN ('EVENT','UNKNOWN','NO_EVENT')),
review_status text NOT NULL, scoring_eligible boolean NOT NULL DEFAULT false CHECK(NOT scoring_eligible),
evidence jsonb NOT NULL, audit jsonb NOT NULL, UNIQUE(case_id,event_code,year));
CREATE TABLE IF NOT EXISTS validation.replays(
case_id text REFERENCES validation.cases,year integer NOT NULL,backend text NOT NULL,
result jsonb NOT NULL,PRIMARY KEY(case_id,year,backend));
CREATE OR REPLACE VIEW validation.forecast_inputs AS
SELECT case_id,local_time,latitude,longitude,zone,gender,time_uncertainty_minutes FROM validation.cases;
GRANT USAGE ON SCHEMA validation TO pc_v62_loader,pc_v62_predictor,pc_v62_evaluator;
GRANT SELECT, INSERT ON validation.cases,validation.observations,validation.replays TO pc_v62_loader;
GRANT SELECT ON validation.forecast_inputs TO pc_v62_predictor;
GRANT SELECT ON validation.cases,validation.observations,validation.replays TO pc_v62_evaluator;
COMMIT;
