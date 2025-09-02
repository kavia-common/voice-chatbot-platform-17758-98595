# Chatbot Database

This container defines the relational schema and SQL migrations for the real-time voice chatbot platform. It stores:
- Users and authentication profiles
- Chat sessions
- Messages (user and assistant)
- Transcripts (ASR results) and related audio metadata
- Minimal API keys table for service integrations (optional)

The schema is designed to support:
- Linking all content to a user (nullable for anon/guest flows)
- Grouping content by session
- Fetching chat history efficiently (by user or by session)
- Storing audio references (URI and stats) and transcript confidence
- Soft deletion for compliance

## Schema Overview

- users
  - id (PK), external_id (optional), email (unique nullable), display_name, created_at, updated_at
- auth_identities
  - id (PK), user_id (FK users.id), provider, provider_user_id, created_at
- sessions
  - id (PK), user_id (FK users.id, nullable), title, status, started_at, ended_at (nullable), metadata (JSON), created_at, updated_at
- messages
  - id (PK), session_id (FK sessions.id), user_id (FK users.id, nullable), role (enum: user/assistant/system), content (text), created_at, metadata (JSONB), deleted_at (nullable)
- transcripts
  - id (PK), session_id (FK sessions.id), message_id (FK messages.id, nullable), user_id (FK users.id, nullable), language, text, confidence (0..1), created_at, metadata (JSONB)
- audio_records
  - id (PK), session_id (FK sessions.id), message_id (FK messages.id, nullable), user_id (FK users.id, nullable), sample_rate_hz, format, channels, bit_depth, duration_ms, size_bytes, storage_uri (text), created_at, metadata (JSONB)
- api_keys (optional)
  - id (PK), user_id (FK users.id), provider (text), key_name, key_hash, created_at, last_used_at (nullable)

## Migrations

- migrations/0001_init.sql: Creates all tables, indexes, and constraints.
- migrations/0002_seed_enums.sql: (Optional) Demonstrates enum creation where supported.

Apply migrations in order.

## Environment

This repo does not run a database itself. The application should provide the database connection and run these migrations. Provide these environment variables in the parent services:

- DB_TYPE: postgresql | mysql | sqlite (targeted base is PostgreSQL)
- DATABASE_URL: e.g. postgres://USER:PASSWORD@HOST:PORT/DB_NAME

These SQL files are targeted primarily at PostgreSQL 13+ (JSONB, generated indexes). If you use MySQL, you may need to adapt JSONB to JSON and tweak enum handling. SQLite also requires minor adaptations.

## Usage

- Use any migration runner (e.g., Alembic with Python, Flyway, Liquibase, or simple psql executions) to run the SQL in migrations in order.
- The backend should:
  - Create a user row (or rely on anon flows where user_id can be NULL).
  - Create a session row when a conversation begins.
  - Insert messages with role=user/assistant/system as the interaction proceeds.
  - Insert transcripts for recognized speech segments with confidence and metadata (timestamps).
  - Insert audio_records for raw/processed audio chunks with storage_uri pointing to your storage (S3, GCS, local path, etc.).

## Query Examples

- Get sessions for a user:
  SELECT * FROM sessions WHERE user_id = $1 ORDER BY started_at DESC;

- Get messages for a session (with transcripts):
  SELECT m.*, t.text AS transcript_text, a.storage_uri
  FROM messages m
  LEFT JOIN transcripts t ON t.message_id = m.id
  LEFT JOIN audio_records a ON a.message_id = m.id
  WHERE m.session_id = $1 AND m.deleted_at IS NULL
  ORDER BY m.created_at ASC;

- Get latest transcript segments for a session:
  SELECT * FROM transcripts WHERE session_id = $1 ORDER BY created_at DESC LIMIT 100;
