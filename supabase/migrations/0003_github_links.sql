-- Each learner's own GitHub account and the repo their solutions are saved to. No passwords or tokens are stored.

CREATE TABLE github_links (
	user_id VARCHAR(64) NOT NULL,
	github_id BIGINT NOT NULL,
	login VARCHAR(80) NOT NULL,
	installation_id BIGINT,
	repo VARCHAR(200),
	auto_save BOOLEAN NOT NULL,
	created_at TIMESTAMP WITH TIME ZONE NOT NULL,
	PRIMARY KEY (user_id)
);

CREATE INDEX ix_github_links_github_id ON github_links (github_id);

-- No policies on purpose: only the API's own database connection may read or write. Supabase's public API gets nothing.
ALTER TABLE github_links ENABLE ROW LEVEL SECURITY;
