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

- SQLite for initial development

- PostgreSQL as a possible future deployment database

- Alembic for database migrations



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



## License



No license has been selected yet.

