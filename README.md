# SmartStay

Python-based hospitality SaaS starter structure.

## Stack
- Frontend: Flet
- Backend: FastAPI
- Database: PostgreSQL
- ORM: SQLAlchemy
- Migrations: Alembic

## Setup
1. Create and activate a Python virtual environment.
2. Install dependencies with `python -m pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and set your own database password and JWT secret.
4. Create the PostgreSQL database `smartstay_db`.

This is a project scaffold, not a production-ready application. Tenant isolation, authentication, authorization, migrations and tests must be implemented and verified before deployment.
