# Ticketing System — Backend

Backend REST API untuk Ticketing System (helpdesk internal Bug & Feature Request). Technical Test PKL untuk PT Wahana Solusi Sistem Indonesia.

## Tech Stack

FastAPI · PostgreSQL · SQLAlchemy · Alembic · JWT (python-jose) · bcrypt · Pydantic

## Fitur

- Auth JWT dengan 3 role: `USER`, `PM_IT`, `STAFF_IT`
- CRUD Ticket + nomor auto-generate (`TCK-2026-001`)
- Workflow status: `OPEN → ASSIGNED → IN_PROGRESS → QA → DONE`
- Assignment & prioritas (PM IT)
- Ticket history & audit trail
- Comment (tambah/edit/hapus sendiri)
- Attachment (upload/download/preview)
- Dashboard & chart data
- Search, filter, sort, pagination
- Notification & activity log
- Soft delete

## Struktur Folder

```
app/
├── core/       # config, database, security, auth dependency
├── models/     # SQLAlchemy models
├── schemas/    # Pydantic schemas
├── routers/    # endpoint per resource
├── services/   # business logic
├── crud/       # query database
└── main.py
alembic/        # migration
uploads/        # file attachment (gitignored)
```

## Instalasi & Menjalankan

```bash
# 1. Clone & masuk folder
git clone <url-repo-ini>
cd ticketing-system-backend

# 2. Virtual environment
python -m venv venv
venv\Scripts\activate      # Windows

# 3. Install dependency
pip install -r requirements.txt

# 4. Buat database
# CREATE DATABASE ticketing_db;  (jalankan di psql)

# 5. Buat file .env di root:
# DATABASE_URL=postgresql://postgres:password@localhost:5432/ticketing_db
# SECRET_KEY=<generate: python -c "import secrets; print(secrets.token_hex(32))">
# ALGORITHM=HS256
# ACCESS_TOKEN_EXPIRE_MINUTES=60

# 6. Migration
alembic upgrade head

# 7. Jalankan server
uvicorn app.main:app --reload
```

Server: `http://127.0.0.1:8000` — Dokumentasi API (Swagger): `http://127.0.0.1:8000/docs`

## Role & Akses

| Role | Akses |
|---|---|
| USER | Buat ticket, lihat ticket sendiri, komentar, upload file |
| PM_IT | Lihat semua ticket, assign/reassign PIC, ubah prioritas & status |
| STAFF_IT | Lihat ticket sebagai PIC, ubah status progress, komentar |

## Endpoint Utama

Auth: `POST /auth/register` `/login` `/logout` · `GET /auth/me`
Users: `GET /users`
Tickets: `POST/GET /tickets` · `GET/PATCH /tickets/{id}` · `PATCH /tickets/{id}/status|assign|priority`
Comments: `POST/GET /tickets/{id}/comments` · `PATCH/DELETE /comments/{id}`
Attachments: `POST/GET /tickets/{id}/attachments` · `GET /attachments/{id}/download`
Dashboard: `GET /dashboard/summary`
Activity: `GET /activity-logs` · `GET/PATCH /notifications`

Detail lengkap parameter & response tiap endpoint tersedia di Swagger (`/docs`).
