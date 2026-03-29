ChemGuard local development

Backend:
- `.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload`

Frontend:
- `cd frontend`
- `..\.venv\Scripts\python.exe -m reflex run`

Notes:
- If you set `API_URL` for the Reflex app, prefer `http://127.0.0.1:8000` over `http://localhost:8000` on Windows.
- The backend defaults to the local SQLite database at `test.db`.
- Redis is optional; if it is not running, the app still works and reports cache status as `disabled`.
