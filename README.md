# Healthcare Backend Management System

A RESTful backend API for managing users, patients, doctors, and patient-doctor assignments built with Django, Django REST Framework, PostgreSQL, and JWT authentication.

## Key Features

- **Custom Email-Based Authentication**: User registration and login using email and password with JWT access and refresh tokens (`djangorestframework-simplejwt`).
- **Patient Management**: Full CRUD operations for patient records with strict per-user ownership isolation (`created_by` assigned server-side).
- **Doctor Management**: Authenticated CRUD operations for managing the doctor directory.
- **Patient-Doctor Mapping**: Assign doctors to owned patients, view mappings for all owned patients or a specific patient, and remove assignments, with database-level `UniqueConstraint` preventing duplicate assignments.
- **Security Hardening**:
  - Centralized DRF exception handler returning generic `404` responses (`{"detail": "Not found."}`) without leaking internal model names.
  - Scoped rate limiting (`30/min`) on login and token refresh endpoints.
  - Environment-based configuration via `python-decouple`.

## Technology Stack

- **Language**: Python 3.14
- **Framework**: Django 5.2, Django REST Framework
- **Authentication**: `djangorestframework-simplejwt`
- **Database**: PostgreSQL 18 (`psycopg`)
- **Configuration**: `python-decouple`

## Project Structure

```text
healthcare_backend/
├── accounts/          # Custom User model, registration, login, token refresh
├── patients/          # Patient model, ownership-scoped ViewSet & validation
├── doctors/           # Doctor model, ViewSet & validation
├── mappings/          # Patient-doctor mapping model, constraints & views
├── config/            # Project settings, root URLs, custom exception handler
├── .env.example       # Environment variable template
├── .gitignore
├── manage.py
└── requirements.txt
```

## Prerequisites

- Python 3.14+
- PostgreSQL 18+ (running locally or accessible over TCP)
- `pip` and `venv`

## Setup & Installation

### 1. Virtual Environment Setup

```bash
python -m venv venv
```

Activate the virtual environment:

- **Windows (PowerShell)**:
  ```powershell
  .\venv\Scripts\Activate.ps1
  ```
- **Windows (CMD)**:
  ```cmd
  venv\Scripts\activate.bat
  ```
- **macOS / Linux**:
  ```bash
  source venv/bin/activate
  ```

### 2. Dependency Installation

```bash
pip install -r requirements.txt
```

### 3. PostgreSQL Database Creation

Create the PostgreSQL database (for example, `healthcare_db`) using `psql` or pgAdmin:

```sql
CREATE DATABASE healthcare_db;
```

### 4. Environment Variable Configuration

Copy `.env.example` to `.env` and fill in your local values:

```bash
cp .env.example .env
```

`.env.example` variables:

```env
SECRET_KEY=
DEBUG=False
ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=healthcare_db
DB_USER=postgres
DB_PASSWORD=
DB_HOST=127.0.0.1
DB_PORT=5432
```

For local development, set `DEBUG=True` and generate a strong `SECRET_KEY`. Keep `DEBUG=False` in production.

### 5. Database Migrations

```bash
python manage.py migrate
```

### 6. Start Development Server

```bash
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/`.

## JWT Authentication Instructions

Protected endpoints require an `Authorization` header using the Bearer scheme:

```http
Authorization: Bearer <access_token>
```

1. Register a user via `POST /api/auth/register/`.
2. Obtain `access` and `refresh` tokens via `POST /api/auth/login/`.
3. Refresh an expired `access` token via `POST /api/auth/token/refresh/`.

---

## API Documentation

### 1. Authentication APIs (`/api/auth/`)

| Method | Endpoint | Auth Required | Description |
|---|---|---|---|
| `POST` | `/api/auth/register/` | No | Register a new user |
| `POST` | `/api/auth/login/` | No | Obtain JWT access and refresh tokens |
| `POST` | `/api/auth/token/refresh/` | No | Refresh JWT access token |

**Register Request (`POST /api/auth/register/`)**:

```json
{
    "name": "Jane Doe",
    "email": "jane@example.com",
    "password": "StrongPassword123!"
}
```

**Register Response (`201 Created`)**:

```json
{
    "id": 1,
    "name": "Jane Doe",
    "email": "jane@example.com"
}
```

**Login Request (`POST /api/auth/login/`)**:

```json
{
    "email": "jane@example.com",
    "password": "StrongPassword123!"
}
```

**Login Response (`200 OK`)**:

```json
{
    "refresh": "<refresh_token>",
    "access": "<access_token>"
}
```

**Refresh Token Request (`POST /api/auth/token/refresh/`)**:

```json
{
    "refresh": "<refresh_token>"
}
```

**Refresh Token Response (`200 OK`)**:

```json
{
    "access": "<new_access_token>"
}
```

---

### 2. Patient APIs (`/api/patients/`)

All patient endpoints require JWT authentication and are scoped to `created_by = request.user`.

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/patients/` | List patients created by the authenticated user |
| `POST` | `/api/patients/` | Create a new patient (`created_by` set server-side) |
| `GET` | `/api/patients/<id>/` | Retrieve a specific owned patient |
| `PUT` / `PATCH` | `/api/patients/<id>/` | Update an owned patient |
| `DELETE` | `/api/patients/<id>/` | Delete an owned patient |

**Create Patient Request (`POST /api/patients/`)**:

```json
{
    "name": "John Smith",
    "age": 35,
    "gender": "male",
    "address": "123 Main Street",
    "phone": "+919876543210"
}
```

**Create Patient Response (`201 Created`)**:

```json
{
    "id": 1,
    "name": "John Smith",
    "age": 35,
    "gender": "male",
    "address": "123 Main Street",
    "phone": "+919876543210",
    "created_by": 1,
    "created_at": "2026-11-27T00:00:00+05:30",
    "updated_at": "2026-11-27T00:00:00+05:30"
}
```

---

### 3. Doctor APIs (`/api/doctors/`)

All doctor endpoints require JWT authentication.

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/doctors/` | List all doctors |
| `POST` | `/api/doctors/` | Create a new doctor |
| `GET` | `/api/doctors/<id>/` | Retrieve a specific doctor |
| `PUT` / `PATCH` | `/api/doctors/<id>/` | Update a doctor |
| `DELETE` | `/api/doctors/<id>/` | Delete a doctor |

**Create Doctor Request (`POST /api/doctors/`)**:

```json
{
    "name": "Dr. Asha Rao",
    "specialization": "Cardiology",
    "email": "asha.rao@hospital.com",
    "phone": "+919876543211"
}
```

**Create Doctor Response (`201 Created`)**:

```json
{
    "id": 1,
    "name": "Dr. Asha Rao",
    "specialization": "Cardiology",
    "email": "asha.rao@hospital.com",
    "phone": "+919876543211",
    "created_at": "2026-11-27T00:00:00+05:30",
    "updated_at": "2026-11-27T00:00:00+05:30"
}
```

---

### 4. Patient-Doctor Mapping APIs (`/api/mappings/`)

All mapping endpoints require JWT authentication and restrict operations to patients owned by the authenticated user.

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/mappings/` | List all mappings for the authenticated user's patients |
| `POST` | `/api/mappings/` | Assign a doctor to an owned patient |
| `GET` | `/api/mappings/<patient_id>/` | List doctors assigned to a specific owned patient |
| `DELETE` | `/api/mappings/<mapping_id>/` | Remove a doctor assignment belonging to an owned patient |

**Create Mapping Request (`POST /api/mappings/`)**:

```json
{
    "patient": 1,
    "doctor": 1
}
```

**Create Mapping Response (`201 Created`)**:

```json
{
    "id": 1,
    "patient": 1,
    "doctor": 1,
    "assigned_at": "2026-11-27T00:00:00+05:30"
}
```

---

### Error Response Examples

**401 Unauthorized** (missing or invalid JWT):

```json
{
    "detail": "Authentication credentials were not provided."
}
```

**404 Not Found** (non-existent or unauthorized patient/doctor/mapping):

```json
{
    "detail": "Not found."
}
```

**400 Bad Request** (duplicate mapping or validation failure):

```json
{
    "non_field_errors": [
        "The fields patient, doctor must make a unique set."
    ]
}
```

## Running Automated Tests

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

## Security Considerations & Production Recommendations

- **Shared Doctor Directory (Implemented Behavior)**: Currently, any authenticated user can create, view, update, and delete doctor records. This matches the assignment specification. For production deployment, role-based access control (RBAC) should be introduced so only administrators or authorized staff can modify or delete doctor records while standard users have read-only access.
- **HTTPS**: Local development runs over HTTP on `127.0.0.1`. In production, enforce HTTPS (`SECURE_SSL_REDIRECT=True`, `SESSION_COOKIE_SECURE=True`, `CSRF_COOKIE_SECURE=True`, and HSTS headers).
- **JWT Logout & Token Blacklisting**: Currently, logout is handled client-side by discarding tokens. For server-side token revocation in production, enable `rest_framework_simplejwt.token_blacklist`, run migrations for the blacklist tables, and add a logout endpoint that blacklists the refresh token.
- **Rate Limiting**: `LoginView` and `RefreshTokenView` use DRF `ScopedRateThrottle` (`30/min` on scope `auth`) to mitigate brute-force attempts without disrupting normal testing.
- **Secrets Management**: Never commit `.env` or real credentials/tokens. Use `.env.example` with placeholder values only.
