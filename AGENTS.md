

\# KCM — Engineering Instructions



\## Project Identity

KCM is an AI chatbot and cognitive engine.

The goal is to develop a modular, reliable and testable

software platform.



\## Architecture

Keep these components independent:



\- API layer

\- Cognitive engine

\- LLM provider layer

\- Database layer

\- Business services

\- Frontend



Do not mix cognitive processing with provider-specific

LLM implementations.



\## Development Rules

1\. Inspect existing code before modifying it.

2\. Prefer modular and reusable components.

3\. Use Python type hints.

4\. Handle exceptions explicitly.

5\. Avoid unnecessary dependencies.

6\. Document important algorithms.

7\. Preserve existing functionality.



\## Testing Rules

1\. Write tests for new functionality.

2\. Reproduce bugs before fixing them.

3\. Add regression tests for confirmed bugs.

4\. Run relevant tests after changes.

5\. Run the complete test suite before completion.

6\. Never claim unexecuted tests passed.

7\. Use isolated test databases.

8\. Mock external LLM calls in unit tests.



\## Database Safety

\- Never modify production data during tests.

\- Never delete databases without approval.

\- Use database migrations for schema changes.



\## Security

\- Never expose API keys or passwords.

\- Never commit environment secrets.

\- Ask before destructive operations.

\- Ask before installing new dependencies.

\- Keep development permissions restricted.



\## Cognitive Engine

Keep cognitive modules independent and testable.



Do not claim learning, memory or advanced reasoning

capabilities until they are actually implemented

and evaluated.



\## Debugging Protocol

For every confirmed bug:



1\. Reproduce the failure.

2\. Identify the root cause.

3\. Write a regression test.

4\. Implement the smallest correct fix.

5\. Run regression tests.

6\. Report the result.



\## Completion Report

Every development task must report:



\- Files created or modified

\- Implementation details

\- Tests executed

\- Tests passed and failed

\- Remaining issues





