# medical-share

A deterministic, tenant-isolated, versioned medical file sharing platform.

## What it is
- Doctors upload file versions
- Permissions are granted explicitly
- Access requires deterministic invariant validation
- All access events are audit logged
- Authorization is enforced in SQL via a single `authorize()` function

## Tech Stack
- **Backend:** FastAPI, PostgreSQL, SQLAlchemy Core, Alembic, MinIO
- **Frontend:** React, TypeScript, Axios
- **Infrastructure:** Docker Compose

## Core Invariant
A file_version may be accessed if and only if:
- A permission row exists
- `revoked_at IS NULL`
- `now() < expires_at`
- `doctor.status = ACTIVE`
- `tenant_id` matches across doctor, permission, and file_version
- `file_version.deleted_at IS NULL`

## Quick Start

### Prerequisites
- Docker Desktop
- Python 3.12
- Node.js 18+
- Git

### Run the project

1. Clone the repo:
```
git clone https://github.com/YOUR_USERNAME/medical-share.git
cd medical-share
```

2. Start infrastructure:
```
docker compose up -d postgres minio
```

3. Start backend:
```
cd backend
python -m venv venv
source venv/Scripts/activate   # Windows Git Bash
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

4. Start frontend:
```
cd ../frontend
npm install
npm start
```

5. Open:
- Frontend: http://localhost:3000
- API Docs: http://127.0.0.1:8000/docs
- MinIO Console: http://localhost:9001 (minioadmin/minioadmin)

### First run setup
Create a tenant in the database:
```
docker exec -it medical_pg psql -U meduser -d medshare -c "INSERT INTO tenant (id, name) VALUES ('00000000-0000-0000-0000-000000000001', 'Demo Clinic');"
```

## API Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /auth/register | Register doctor or patient |
| POST | /auth/login | Login and get JWT |
| POST | /files/upload | Upload a file |
| GET | /files/{id}/access | Access a file via presigned URL |
| POST | /permissions | Grant permission |
| POST | /permissions/{id}/revoke | Revoke permission |

## Project Structure
```
medical-share/
├── docker-compose.yml
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── db.py
│   │   ├── dependencies.py
│   │   ├── models/tables.py
│   │   ├── services/
│   │   │   ├── authorize.py    ← Core invariant
│   │   │   ├── auth_service.py
│   │   │   ├── file_service.py
│   │   │   └── permission_service.py
│   │   └── api/
│   │       ├── auth.py
│   │       ├── files.py
│   │       └── permissions.py
│   └── migrations/
└── frontend/
    └── src/
        ├── api/axios.ts
        └── pages/
```
