# KCM - Karnaval Cognitive Machine



KCM is an experimental AI chatbot and cognitive-engine project designed with a modular architecture.



Its long-term goal is to explore how conversational AI can be structured around a separate cognitive layer rather than relying entirely on a language model.



## Project Status



- Current phase: Initial foundation

- Development status: Under construction

- Repository: Being rebuilt from scratch



Features will be considered implemented only after development and testing.



## Core Design Principles



- Modularity: Keep the API, cognitive engine, providers, database, and frontend separate.

- Testability: Design components to be tested independently.

- Reliability: Add regression tests for confirmed bugs.

- Provider independence: Keep cognition independent of any specific language model.

- Data integrity: Use controlled database changes and migrations.

- Transparency: Do not claim capabilities that have not been implemented and evaluated.



## Planned Architecture



```text

KCM_GPT/

|-- backend/

|   |-- app/

|   |   |-- api/

|   |   |   |-- v1/

|   |   |       |-- routes/

|   |   |-- cognitive/

|   |   |-- core/

|   |   |-- database/

|   |   |-- models/

|   |   |-- providers/

|   |   |-- schemas/

|   |   |-- services/

|   |-- migrations/

|   |-- tests/

|       |-- api/

|       |-- integration/

|       |-- regression/

|       |-- unit/

|-- docs/

|-- frontend/

|-- AGENTS.md

|-- .gitignore

|-- README.md

```



## Planned Technology Stack



### Backend

- Python

- FastAPI

- Pydantic

- SQLAlchemy



### Database

- PostgreSQL as the primary production database

- SQLite for isolated automated tests

- Alembic for explicit database migrations



### Testing and Quality

- pytest

- HTTPX

- Ruff



### Frontend

- Angular



The technology stack may be revised when justified by implementation requirements.



## Initial Development Goals



1. Establish a reliable backend foundation.

2. Implement a health-check endpoint.

3. Establish database connectivity and migrations.

4. Implement conversation and message persistence.

5. Introduce a language-model provider interface.

6. Implement a deterministic mock provider for testing.

7. Build the first working chatbot interaction.

8. Establish automated unit, integration, API, and regression tests.

9. Develop the frontend after the backend API is stable.



## Testing Philosophy



Testing is a core part of KCM development.



- Every important component should have appropriate tests.

- External language-model services should be mocked in automated tests.

- Tests should use isolated test databases.

- Confirmed bugs should receive regression tests.

- Changes should be checked against the existing test suite.

- A feature should not be considered complete merely because it runs once.



## Development Rules



Detailed development and coding-agent instructions are maintained in `AGENTS.md`.



All contributors and coding agents should read that file before modifying the project.



## Current Scope



The immediate objective is to build a stable, testable foundation.



Advanced cognitive capabilities, persistent learning, and other experimental features will be considered after the foundational architecture is working reliably.

## Backend setup

The backend requires Python 3.12 and [uv](https://docs.astral.sh/uv/). The project
declares its Python version in `.python-version`; `uv` uses it when selecting Python.

### Windows PowerShell

Install `uv` from an elevated PowerShell prompt, then open a new terminal:

```powershell
winget install --id astral-sh.uv --exact
```

From the repository root, install Python 3.12 and the locked project dependencies,
then start the API:

```powershell
uv python install 3.12
uv sync --locked
uv run uvicorn backend.app.main:app --reload
```

### Windows Command Prompt

```bat
winget install --id astral-sh.uv --exact
```

Open a new Command Prompt, change to the repository root, and run:

```bat
uv python install 3.12
uv sync --locked
uv run uvicorn backend.app.main:app --reload
```

The health endpoint is available at `http://127.0.0.1:8000/api/v1/health`.
Run checks from the repository root with:

```text
uv run pytest
uv run ruff check backend
uv run ruff format --check backend
```

### Database configuration and migrations

Set `KCM_DATABASE_URL` through the process environment or deployment secret manager
when database access is needed. Production URLs must use the `postgresql+psycopg`
driver and include `sslmode=verify-full`. Production migrations require a separate
`KCM_MIGRATION_DATABASE_URL` using a migration-only database role. The application
does not run migrations during startup.

Run migrations explicitly from the repository root after setting the appropriate
database URL:

```text
uv run alembic -c backend/migrations/alembic.ini upgrade head
```

### TestClient compatibility note

The currently locked Starlette TestClient emits an upstream deprecation warning when it
falls back to the approved `httpx` dependency and recommends `httpx2`. The fallback
continues to pass the P0 tests. P0 does not add `httpx2`; review this compatibility when
updating the dependency lockfile.



## License



No license has been selected yet.

