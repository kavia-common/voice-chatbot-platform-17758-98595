# Backend Integration with Chatbot Database

This backend currently does not include DB access code. To integrate with the provided database schema:

1) Configure environment variables in the backend:
   - DATABASE_URL (e.g., postgresql://USER:PASSWORD@HOST:5432/DB_NAME)

2) Ensure migrations in chatbot_database/migrations are applied before starting the API.

3) Minimal flow:
   - On session start: insert into sessions (user_id, title, status='active').
   - For each user utterance:
       a) Save audio_records (with storage_uri of captured audio chunk if persisted)
       b) Save transcripts (recognized text with confidence)
       c) Save messages role='user' content=<transcript text | user text>
   - For each assistant reply:
       a) Save messages role='assistant' content=<assistant text>
       b) If TTS is generated, create audio_records with storage_uri of the audio artifact.
   - On session end: update sessions set status='ended', ended_at=NOW().

4) Suggested queries:
   - Get sessions for a user:
       SELECT * FROM sessions WHERE user_id = $1 ORDER BY started_at DESC;

   - Get messages for a session including transcript and audio metadata:
       SELECT m.*, t.text AS transcript_text, a.storage_uri
       FROM messages m
       LEFT JOIN transcripts t ON t.message_id = m.id
       LEFT JOIN audio_records a ON a.message_id = m.id
       WHERE m.session_id = $1 AND m.deleted_at IS NULL
       ORDER BY m.created_at ASC;

5) Soft delete messages:
   - UPDATE messages SET deleted_at = NOW() WHERE id = $1;

6) Recommended indices are already created for fast retrieval.

Note:
- The backend should avoid storing raw secrets in api_keys; only store hashes/fingerprints.
- For anonymous users, allow NULL user_id in sessions/messages/transcripts/audio_records and associate later if needed.
