# logsentry
An AI-powered application for log analysis, error detection, pattern identification, and incident investigation using Python, FastAPI, and Ollama.

## Backend log storage

The backend uses Supabase Postgres for log metadata and entries, and a Supabase
Storage bucket for the uploaded files.

1. Create a Supabase Storage bucket (private is recommended; the default name
   expected by the app is `logs`).
2. From the `backend` directory, install dependencies and configure `.env`
   (either in `backend` or `backend/app`):

   ```text
   DATABASE_URL=postgresql://postgres:<password>@<host>:5432/postgres
   SUPABASE_URL=https://<project-ref>.supabase.co
   SUPABASE_KEY=<server-side-secret-or-service-role-key>
   SUPABASE_BUCKET=logs
   ```

   `SUPABASE_KEY` must be a server-side Supabase secret/service-role key, not
   the publishable (anon) key; Storage uploads are restricted by row-level
   security when using the publishable key. Keep this key private and never
   expose it in frontend code.

   Alternatively, configure `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`,
   and `DB_NAME` instead of `DATABASE_URL`.
3. Apply the database schema and start the API:

   ```powershell
   .\venv\Scripts\python.exe -m pip install -r requirements.txt
   .\venv\Scripts\alembic.exe upgrade head
   .\venv\Scripts\uvicorn.exe app.main:app --reload
   ```

The upload endpoint accepts `.log` and `.txt` files at `POST /api/logs/upload`.
Uploaded batches can be listed with `GET /api/logs/batches`; retrieve entries
with `GET /api/logs/batches/{batch_id}/logs` and INFO/WARNING/ERROR totals with
`GET /api/logs/batches/{batch_id}/counts`.
