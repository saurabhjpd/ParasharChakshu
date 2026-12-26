BEGIN;
DO $$ BEGIN
IF current_database() <> 'parashar_validation_v62' THEN RAISE EXCEPTION 'Wrong database'; END IF;
END $$;
SET LOCAL ROLE pc_v62_owner;
CREATE TABLE IF NOT EXISTS validation.v63_evidence (
  case_id text REFERENCES validation.cases,
  event_code text NOT NULL CHECK(event_code='FIRST_MARRIAGE'),
  year int NOT NULL,
  disposition text NOT NULL CHECK(disposition IN ('PRIOR_YEAR_INFERENCE','ORDINAL_CONFLICT')),
  evidence jsonb NOT NULL, human_reviewed boolean NOT NULL DEFAULT false CHECK(NOT human_reviewed),
  PRIMARY KEY(case_id,event_code,year));
CREATE TABLE IF NOT EXISTS validation.v63_event_scores (
  case_id text REFERENCES validation.cases,
  year int NOT NULL, event_code text NOT NULL, evidence jsonb NOT NULL,
  scoring_eligible boolean NOT NULL DEFAULT false CHECK(NOT scoring_eligible),
  PRIMARY KEY(case_id,year,event_code));
GRANT SELECT,INSERT ON validation.v63_evidence,validation.v63_event_scores TO pc_v62_loader;
GRANT SELECT ON validation.v63_evidence,validation.v63_event_scores TO pc_v62_evaluator;
COMMIT;
