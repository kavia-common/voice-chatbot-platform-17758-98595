# Migration Guide

This folder contains raw SQL migrations designed for PostgreSQL 13+.

Recommended approaches to apply migrations:
1) Using psql:
   PGPASSWORD=PASSWORD psql "postgresql://USER@HOST:5432/DB_NAME" -f migrations/0001_init.sql
   PGPASSWORD=PASSWORD psql "postgresql://USER@HOST:5432/DB_NAME" -f migrations/0002_seed_enums.sql

2) Using a migration tool:
   - Flyway or Liquibase can run pure SQL migrations in order.
   - Alembic (Python) can also run raw SQL via script directives.
   - Prisma, Knex, etc., can call these SQL files from a seed step.

Backend integration:
- On service startup, ensure these migrations have been applied.
- Backend should use the following relationships:
  - Create a sessions row at the beginning of a conversation.
  - Insert messages with role=user/assistant/system for each exchange.
  - Link transcripts to a session and optionally to a message (if transcript is the recognized user speech that leads to a message).
  - Store audio_records for captured or synthesized audio with a storage_uri the backend can later fetch or stream.
- When ending a session, set sessions.ended_at and update status to 'ended'.

Soft deletion:
- messages.deleted_at allows removing items from UX while retaining history for audits. Filter WHERE deleted_at IS NULL to hide.

Note on portability:
- JSONB, generated extensions, and enums are Postgres-specific. For MySQL/SQLite, adapt types and remove/replace enum.
