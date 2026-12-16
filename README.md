# Doc's Appointment: Doctor-Patient Appointment Scheduling

A full-stack appointment scheduling system with three roles:

- **Patients** request an appointment for a future date and time window.
- **Doctors** publish the hours they are available.
- **Admins** match each pending request to a doctor who is free, which creates the appointment and notifies both sides.

| Layer | Technology |
|---|---|
| API | Python 3.10+, **FastAPI**, Uvicorn |
| Data access | **SQLAlchemy 2.0** ORM, **Alembic** migrations, SQLite by default (PostgreSQL / SQL Server supported) |
| Validation and settings | Pydantic v2, pydantic-settings |
| Auth | JWT (PyJWT, HS256), bcrypt password hashing, role-based authorization |
| Frontend | Angular 17 (standalone components), FullCalendar |
| Tests | pytest |

---

## Quick start

You need **Python 3.10+** and **Node.js 18.13+** (20 or 22 recommended).
(IMPORTANT!! USE THIS IN VSCODE: Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force)
### 1. Backend (terminal 1)

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
alembic upgrade head          # creates docs_appointment.db with all tables
python seed.py                # optional: demo users (see below)
uvicorn app.main:app --reload --port 5085
```

The API runs at `http://localhost:5085`, with interactive docs at **http://localhost:5085/docs**.

### 2. Frontend (terminal 2)

```bash
cd frontend
npm install
npm start                     # ng serve on http://localhost:4200
```

Open **http://localhost:4200**, register an account (or use a demo user) and log in.

### Demo users (created by `python seed.py`)

| Role | Email | Password |
|---|---|---|
| Admin | admin@test.com | Admin@123 |
| Doctor | doctor@test.com | Doctor@123 |
| Patient | patient@test.com | Patient@123 |

### Running from VS Code

Open the repository folder in VS Code. The **Run and Debug** panel has:

- **Backend: FastAPI (port 5085)**: starts the API with the debugger attached. Select the `backend/.venv` interpreter first.
- **Frontend: ng serve (port 4200)**
- **Full stack**: starts both.
- **Backend: tests**

---

## Typical flow

1. A **doctor** clicks a future date on the calendar and adds one or more availability slots.
2. A **patient** clicks a future date and requests a time window, which becomes a *Pending* request.
3. An **admin** clicks the request, presses **Find Available Doctors**, and assigns one.
   - Slots that touch or overlap are merged, so a doctor available 10:00–12:00 and 12:00–14:00 can take an 11:00–13:00 request.
   - Doctors who already have an overlapping appointment are excluded.
4. The appointment is created, the request becomes *Approved*, and both the patient and the doctor get a notification (bell icon).

---

## Architecture

The backend uses a classic three-layer design: Controller → Service → Repository → Database.

```
HTTP request
   │
   ├─ CORSMiddleware
   ├─ ExceptionHandlingMiddleware      typed exceptions → {"error", "timestamp"} JSON
   │
   ├─ Controllers  (app/controllers)    routing, auth requirements, status codes
   │     └─ depend on service interfaces, injected with FastAPI Depends()
   ├─ Services     (app/services)       business rules and validation
   │     └─ depend on IRepository[T]
   ├─ Repository   (app/repositories)   generic CRUD + find(criteria) over SQLAlchemy
   └─ Database     (app/data)           engine, one Session per request
```

| Concern | Where |
|---|---|
| Entry point, middleware pipeline, router registration | `app/main.py` |
| Settings (`.env` / environment variables) | `app/core/config.py` |
| Dependency wiring (interface → implementation) | `app/core/dependencies.py` |
| Bearer authentication and `authorize(*roles)` | `app/core/security.py` |
| Validation error responses (400 problem details) | `app/core/problem_details.py` |
| Token creation and validation | `app/helpers/jwt_helper.py` |
| Domain models | `app/models/` |
| Request/response DTOs | `app/dtos/` |
| Entity response schemas | `app/schemas/` |
| Typed business exceptions | `app/exceptions/` |
| Migrations | `alembic/versions/` |

### Frontend

- `services/auth.service.ts` and `services/api.service.ts` handle all HTTP calls. The base URL is in `src/environments/environment.ts`.
- `interceptors/auth.interceptor.ts` attaches the JWT to every request.
- `guards/auth.guard.ts` protects `/patient`, `/doctor` and `/admin` by role.
- Each dashboard is a FullCalendar month view with modals for its actions.

---

## Database schema

```
Users (Id, Email UNIQUE, PasswordHash, Role, Name, CreatedAt)
  │
  ├─< AppointmentRequests (Id, PatientId, RequestDate, StartTime, EndTime, Status, CreatedAt)
  │         │
  │         └─< Appointments (Id, RequestId, PatientId, DoctorId, AppointmentDate,
  │                           StartTime, EndTime, Status, CreatedAt)
  │                   │
  ├─< DoctorAvailability (Id, DoctorId, AvailableDate, StartTime, EndTime, CreatedAt)
  │                   │
  └─< Notifications (Id, UserId, Title, Message, DoctorName, PatientName, AppointmentDate,
                     AppointmentStartTime, AppointmentEndTime, RelatedAppointmentId → CASCADE, CreatedAt)
```

`Status` is an integer: `0 Pending, 1 Approved, 2 Scheduled, 3 Completed, 4 Cancelled`.

---

## API reference

All endpoints except `/api/auth/*` need `Authorization: Bearer <token>`. A missing or invalid token returns **401**, and the wrong role returns **403**.

| Method | Path | Role | Description |
|---|---|---|---|
| POST | `/api/auth/register` | public | `{email, password, name, role}` → 201 |
| POST | `/api/auth/login` | public | `{email, password}` → `{token, user}` |
| POST | `/api/patient/request` | Patient | `{requestDate, startTime, endTime}` → 201 |
| GET | `/api/patient/my-requests` | Patient | The patient's requests |
| GET | `/api/patient/my-appointments` | Patient | The patient's appointments |
| POST | `/api/doctor/availability` | Doctor | `{availableDate, startTime, endTime}` → 201, or 409 on overlap |
| GET | `/api/doctor/availability` | Doctor | The doctor's slots |
| GET | `/api/doctor/availability/{id}` | Doctor | One slot |
| DELETE | `/api/doctor/availability/{id}` | Doctor | 204, or 409 if an appointment overlaps it |
| GET | `/api/doctor/my-appointments` | Doctor | The doctor's appointments |
| GET | `/api/admin/pending-requests` | Admin | All pending requests |
| GET | `/api/admin/available-doctors?date=&startTime=&endTime=` | Admin | Free doctors for a window |
| POST | `/api/admin/assign` | Admin | `{requestId, doctorId, availabilityId}` → 201, or 409 if the doctor is busy |
| GET | `/api/admin/all-appointments` | Admin | All appointments |
| GET | `/api/notification` | any | The user's notifications, newest first |
| GET | `/api/notification/count` | any | Number of notifications |
| DELETE | `/api/notification/{id}` | any | Dismiss a notification |

Business errors return `{"error": "...", "timestamp": "..."}` with 400, 401, 404 or 409. Invalid request bodies return a 400 problem-details object with an `errors` map.

Dates are sent as `YYYY-MM-DD` and returned as `YYYY-MM-DDT00:00:00`. Times are `HH:MM` or `HH:MM:SS`.

---

## Configuration

Copy `backend/.env.example` to `backend/.env` to override any setting:

| Key | Default |
|---|---|
| `APP_ENV` | `Development` (enables `/docs`) |
| `DATABASE_URL` | `sqlite:///backend/docs_appointment.db` |
| `JWT_KEY` | a development-only key. **Change it for anything shared** |
| `JWT_ISSUER` / `JWT_AUDIENCE` | `DocsAppointmentAPI` / `DocsAppointmentApp` |
| `JWT_EXPIRE_MINUTES` | `1440` |
| `CORS_ORIGINS` | `["http://localhost:4200"]` |

To use **PostgreSQL** or **SQL Server**, install the driver listed at the bottom of `requirements.txt`, set `DATABASE_URL`, and run `alembic upgrade head`.

If you change a model, create a migration with:

```bash
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

---

## Tests

```bash
cd backend
pytest
```

The tests create a temporary SQLite database. They cover registration and login, authentication and role checks, validation errors, availability overlap rules, slot merging, assignment conflicts, notifications and ownership checks.

---

## Known limitations

- Any user can register with any role, including Admin.
- Assigning does not re-check that the request is still pending, that the chosen slot belongs to the doctor, or whether the patient already has an overlapping appointment. Each write is committed separately, with no single transaction around an assignment.
- "Today or earlier" dates and start-before-end are checked only in the browser.
- The doctor calendar hides an entire availability slot once any appointment overlaps it, instead of showing the remaining free time.
- Notifications have no read state: the count is the total, and dismissing deletes the notification.
- There is no cancellation, recurring availability, e-mail/SMS, or time-zone support.

