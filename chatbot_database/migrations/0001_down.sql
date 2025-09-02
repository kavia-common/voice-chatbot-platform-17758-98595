-- Best-effort down migration for 0001

DROP TRIGGER IF EXISTS set_sessions_updated_at ON sessions;
DROP TRIGGER IF EXISTS set_users_updated_at ON users;
DROP FUNCTION IF EXISTS set_updated_at;

DROP TABLE IF EXISTS api_keys;
DROP TABLE IF EXISTS audio_records;
DROP TABLE IF EXISTS transcripts;
DROP TABLE IF EXISTS messages;
DROP TABLE IF EXISTS sessions;
DROP TABLE IF EXISTS auth_identities;
DROP TABLE IF EXISTS users;

DO $$
BEGIN
  IF EXISTS (SELECT 1 FROM pg_type WHERE typname = 'message_role') THEN
    DROP TYPE message_role;
  END IF;
END$$;
