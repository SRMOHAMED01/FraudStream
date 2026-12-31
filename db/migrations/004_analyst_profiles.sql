CREATE TABLE IF NOT EXISTS analyst_profiles (
    actor_id text PRIMARY KEY,
    display_name text NOT NULL CHECK (char_length(btrim(display_name)) BETWEEN 1 AND 50),
    timezone text NOT NULL,
    start_page text NOT NULL
);
