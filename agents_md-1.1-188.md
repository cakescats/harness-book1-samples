# AGENTS.md

## Project Overview
Python 3.11 FastAPI backend, PostgreSQL 15.

## Quick Start
- Install: `make setup`
- Test: `make test`
- Full verification: `make check`

## Hard Constraints
- All APIs must use OAuth 2.0 authentication
- All database queries must use SQLAlchemy 2.0 syntax
- All PRs must pass pytest + mypy --strict + ruff check

## Work Rules
- Work on one feature at a time (WIP=1)
- Only start the next feature after the current one passes end-to-end verification

## Topic Docs
- API Design Patterns (`docs/api-patterns.md`)
- Database Rules (`docs/database-rules.md`)
