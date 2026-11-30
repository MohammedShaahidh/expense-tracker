# Expense Tracker API (REST & GraphQL)

A personal expense tracker built with **FastAPI**, **SQLAlchemy**, **SQLite**, **Pydantic**, **Strawberry GraphQL**, and a single-page plain **HTML/CSS/JavaScript** frontend.

## Requirements
- Python 3.11+ (verified on Python 3.15.2)
- Git
- A terminal
- Optional: Postman (to import and run the collection GUI)

## Setup (Fresh Environment)

### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Windows PowerShell
```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Configuration
By default, the application uses a local SQLite database file (`./expense_tracker.db`). You can override this with the `DATABASE_URL` environment variable:

```bash
export DATABASE_URL="sqlite:///./expense_tracker.db"
```

## Seed the Database
Run the repeatable seed script (safe to run multiple times without creating duplicate rows):

```bash
python -m scripts.seed
```

This creates tables if needed and seeds **5 categories** (`Food`, `Transport`, `Rent`, `Fun`, `Utilities`) and **12 expenses** across `2026-03` and `2026-04`.

## Start the Application
```bash
fastapi dev app/main.py
```

*(If port `8000` is already in use on your machine, add `--port 8001`.)*

## Access URLs
- **Frontend UI:** `http://127.0.0.1:8000/`
- **REST OpenAPI Docs (Swagger UI):** `http://127.0.0.1:8000/docs`
- **GraphiQL IDE:** `http://127.0.0.1:8000/graphql`

## Run Automated Tests
Tests run against an isolated temporary SQLite database per test (`tmp_path` + `app.dependency_overrides[get_db]`) and never touch `expense_tracker.db`:

```bash
pytest -v
```

## API & Tooling Documentation
- API contract: [MD_Files/API_CONTRACT.md](MD_Files/API_CONTRACT.md)
- cURL lifecycle guide: [curl.md](curl.md)
- Postman collection export: [postman/Expense_Tracker_API.postman_collection.json](postman/Expense_Tracker_API.postman_collection.json)
- Architecture & review docs: [MD_Files/TECHNICAL_DESIGN.md](MD_Files/TECHNICAL_DESIGN.md), [MD_Files/REVIEW_CHECKLIST.md](MD_Files/REVIEW_CHECKLIST.md)
