-- First schema. Applied migrations are never edited: add a new numbered file instead (checked by scripts/check_migrations.py).

CREATE TABLE concept_reads (
	id SERIAL NOT NULL, 
	module_id VARCHAR(32) NOT NULL, 
	concept_id VARCHAR(32) NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (module_id, concept_id)
);
CREATE INDEX ix_concept_reads_module_id ON concept_reads (module_id);

-- single-user mode: lock the table down. The API uses the service role / owner connection.
ALTER TABLE concept_reads ENABLE ROW LEVEL SECURITY;

CREATE TABLE exercise_attempts (
	id SERIAL NOT NULL, 
	module_id VARCHAR(32) NOT NULL, 
	exercise_id VARCHAR(96) NOT NULL, 
	code TEXT NOT NULL, 
	passed BOOLEAN NOT NULL, 
	tests_passed INTEGER NOT NULL, 
	tests_total INTEGER NOT NULL, 
	synced_path VARCHAR(300), 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id)
);
CREATE INDEX ix_exercise_attempts_exercise_id ON exercise_attempts (exercise_id);
CREATE INDEX ix_exercise_attempts_module_id ON exercise_attempts (module_id);

-- single-user mode: lock the table down. The API uses the service role / owner connection.
ALTER TABLE exercise_attempts ENABLE ROW LEVEL SECURITY;

CREATE TABLE project_submissions (
	id SERIAL NOT NULL, 
	module_id VARCHAR(32) NOT NULL, 
	repo_url VARCHAR(300) NOT NULL, 
	score FLOAT NOT NULL, 
	passed BOOLEAN NOT NULL, 
	report JSON NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id)
);
CREATE INDEX ix_project_submissions_module_id ON project_submissions (module_id);

-- single-user mode: lock the table down. The API uses the service role / owner connection.
ALTER TABLE project_submissions ENABLE ROW LEVEL SECURITY;

CREATE TABLE study_logs (
	id SERIAL NOT NULL, 
	day DATE NOT NULL, 
	minutes INTEGER NOT NULL, 
	module_id VARCHAR(32), 
	note VARCHAR(500) NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id)
);
CREATE INDEX ix_study_logs_day ON study_logs (day);

-- single-user mode: lock the table down. The API uses the service role / owner connection.
ALTER TABLE study_logs ENABLE ROW LEVEL SECURITY;
