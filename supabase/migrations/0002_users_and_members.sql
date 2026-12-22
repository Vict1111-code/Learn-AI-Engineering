-- Separate progress per person, plus the list of invited people.
-- Rows created before sign-in existed belong to the 'local' user, which nobody can sign in as.

ALTER TABLE concept_reads ADD COLUMN user_id VARCHAR(64) NOT NULL DEFAULT 'local';
ALTER TABLE exercise_attempts ADD COLUMN user_id VARCHAR(64) NOT NULL DEFAULT 'local';
ALTER TABLE project_submissions ADD COLUMN user_id VARCHAR(64) NOT NULL DEFAULT 'local';
ALTER TABLE study_logs ADD COLUMN user_id VARCHAR(64) NOT NULL DEFAULT 'local';

CREATE INDEX ix_concept_reads_user_id ON concept_reads (user_id);
CREATE INDEX ix_exercise_attempts_user_id ON exercise_attempts (user_id);
CREATE INDEX ix_project_submissions_user_id ON project_submissions (user_id);
CREATE INDEX ix_study_logs_user_id ON study_logs (user_id);

ALTER TABLE concept_reads DROP CONSTRAINT concept_reads_module_id_concept_id_key;
ALTER TABLE concept_reads ADD CONSTRAINT concept_reads_user_id_module_id_concept_id_key UNIQUE (user_id, module_id, concept_id);

CREATE TABLE members (
	email VARCHAR(320) NOT NULL,
	invited_by VARCHAR(320) NOT NULL,
	created_at TIMESTAMP WITH TIME ZONE NOT NULL,
	PRIMARY KEY (email)
);

-- No policies on purpose: only the API's own database connection may read or write. Supabase's public API gets nothing.
ALTER TABLE members ENABLE ROW LEVEL SECURITY;
