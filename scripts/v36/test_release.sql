-- Only run on an isolated copy restored for this test.
BEGIN;
DO $$ BEGIN
 IF current_database() !~ '^pc361qa_[0-9]+$' THEN RAISE EXCEPTION 'Expected disposable QA database'; END IF;
END $$;
INSERT INTO knowledge.knowledge_releases(release_code, description,is_active,manifest_sha256,rule_count,created_at)
 SELECT 'qa_mutation','Disposable mutation',false,'',rule_count,now() FROM knowledge.knowledge_releases WHERE release_code='v36.0.0'
 RETURNING id AS release_id \gset
SELECT v.id AS original_id FROM knowledge.rules r JOIN knowledge.rule_versions v ON v.rule_id=r.id
 WHERE r.rule_id='CL:JU-ME-C03' and version_no=1 \gset
INSERT INTO knowledge.rule_versions(rule_id,version_no,condition_schema_version,condition_tree,summary_en,summary_hi,interpretation_en,interpretation_hi,ambiguities,qualifies,version_sha256,change_reason,created_at)
 SELECT rule_id,2,condition_schema_version,jsonb_set(condition_tree,'{any,0,value}','[1]'),summary_en,summary_hi,interpretation_en,interpretation_hi,ambiguities,qualifies,'','QA mutation',now()
 FROM knowledge.rule_versions WHERE id=:original_id RETURNING id AS new_id \gset
INSERT INTO knowledge.release_members
SELECT :release_id,CASE rule_version_id WHEN :original_id THEN :new_id ELSE rule_version_id END
 FROM knowledge.release_members m JOIN knowledge.knowledge_releases r ON m.release_id=r.id WHERE r.release_code='v36.0.0';
COMMIT;
