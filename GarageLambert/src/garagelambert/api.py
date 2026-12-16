from contextlib import asynccontextmanager, contextmanager
from datetime import date, datetime, time, timedelta, timezone
import hashlib
import hmac
import os
from pathlib import Path
import re
import secrets
import sqlite3
from typing import Annotated, Literal
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field, field_validator


DATABASE_PATH = Path(__file__).resolve().parents[2] / "data" / "garage-lambert.sqlite3"
ACTIVE_STATUSES = ("pending", "confirmed")
REGULAR_STARTS = ("08:00", "09:30", "11:00", "13:30", "15:00")
TYRE_STARTS = ("08:00", "08:30", "09:00", "09:30", "10:00", "10:30")
SEASONAL_MONTHS = (3, 4, 10, 11)
SERVICES = (
    {
        "id": "vidange",
        "name": "Vidange & entretien courant",
        "price": 89,
        "duration_minutes": 60,
        "description": "Entretien courant et contrôles essentiels.",
    },
    {
        "id": "entretien-complet",
        "name": "Entretien complet",
        "price": 179,
        "duration_minutes": 120,
        "description": "Révision complète selon votre véhicule.",
    },
    {
        "id": "pneus",
        "name": "Changement de pneus saisonnier",
        "price": 49,
        "duration_minutes": 30,
        "description": "Créneaux dédiés pendant les périodes pneus.",
    },
    {
        "id": "diagnostic",
        "name": "Diagnostic",
        "price": 45,
        "duration_minutes": 45,
        "description": "Recherche de panne et premier bilan.",
    },
)
SESSION_DURATION = timedelta(hours=8)
PASSWORD_HASH_ITERATIONS = 600_000
bearer_scheme = HTTPBearer(auto_error=False)


class ReservationCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    service_id: str
    appointment_date: date
    time: str = Field(pattern=r"^\d{2}:\d{2}$")
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    phone: str = Field(min_length=5, max_length=30)
    vehicle_make: str = Field(min_length=1, max_length=100)
    vehicle_model: str = Field(min_length=1, max_length=100)


class ReservationStatusUpdate(BaseModel):
    status: Literal["confirmed", "rejected", "cancelled"]


class LoginRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        normalized = value.lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", normalized):
            raise ValueError("Adresse e-mail invalide.")
        return normalized


class UserCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    display_name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=12, max_length=128)
    role: Literal["admin", "user"] = "user"

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        normalized = value.lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", normalized):
            raise ValueError("Adresse e-mail invalide.")
        return normalized


class UserProfileUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    display_name: str | None = Field(default=None, min_length=1, max_length=100)
    email: str | None = Field(default=None, min_length=5, max_length=254)
    password: str | None = Field(default=None, min_length=12, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", normalized):
            raise ValueError("Adresse e-mail invalide.")
        return normalized


class AdminUserUpdate(UserProfileUpdate):
    role: Literal["admin", "user"] | None = None
    is_active: bool | None = None


def _connect() -> sqlite3.Connection:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


@contextmanager
def _database_connection():
    connection = _connect()
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def _initialize_database() -> None:
    with _database_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS reservations (
                id TEXT PRIMARY KEY,
                service_id TEXT NOT NULL,
                service_name TEXT NOT NULL,
                price INTEGER NOT NULL,
                duration_minutes INTEGER NOT NULL,
                appointment_date TEXT NOT NULL,
                start_time TEXT NOT NULL,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                vehicle_make TEXT NOT NULL,
                vehicle_model TEXT NOT NULL,
                status TEXT NOT NULL CHECK (
                    status IN ('pending', 'confirmed', 'rejected', 'cancelled')
                ),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_reservations_day_status
            ON reservations (appointment_date, status)
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                display_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('admin', 'user')),
                is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                token_hash TEXT PRIMARY KEY,
                user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                expires_at TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_sessions_user_id ON sessions (user_id)"
        )
        connection.execute(
            "DELETE FROM sessions WHERE expires_at <= ?",
            (_utc_now().isoformat(),),
        )
        user_count = connection.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        admin_email = os.getenv("GARAGE_ADMIN_EMAIL", "").strip().lower()
        admin_password = os.getenv("GARAGE_ADMIN_PASSWORD", "")
        if user_count == 0 and (admin_email or admin_password):
            if not admin_email or not admin_password:
                raise RuntimeError(
                    "GARAGE_ADMIN_EMAIL et GARAGE_ADMIN_PASSWORD doivent être définis ensemble."
                )
            if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", admin_email):
                raise RuntimeError("GARAGE_ADMIN_EMAIL doit être une adresse valide.")
            if len(admin_password) < 12:
                raise RuntimeError("GARAGE_ADMIN_PASSWORD doit contenir au moins 12 caractères.")
            connection.execute(
                """
                INSERT INTO users (id, display_name, email, password_hash, role)
                VALUES (?, ?, ?, ?, 'admin')
                """,
                (str(uuid4()), "Administrateur", admin_email, _hash_password(admin_password)),
            )


@asynccontextmanager
async def lifespan(_: FastAPI):
    _initialize_database()
    yield


app = FastAPI(
    title="Garage Lambert API",
    description="API de démonstration pour les réservations et le planning.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"^http://(localhost|127\.0\.0\.1):\d+$",
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PASSWORD_HASH_ITERATIONS
    )
    return f"pbkdf2_sha256${PASSWORD_HASH_ITERATIONS}${salt.hex()}${password_hash.hex()}"


def _verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, iterations, salt_hex, expected_hash = stored_hash.split("$")
        if algorithm != "pbkdf2_sha256":
            return False
        actual_hash = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iterations)
        )
        return hmac.compare_digest(actual_hash.hex(), expected_hash)
    except (ValueError, TypeError):
        return False


def _public_user(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "display_name": row["display_name"],
        "email": row["email"],
        "role": row["role"],
        "is_active": bool(row["is_active"]),
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def _unauthorized() -> HTTPException:
    return HTTPException(
        status_code=401,
        detail="Authentification requise.",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> dict:
    if credentials is None:
        raise _unauthorized()
    token_hash = hashlib.sha256(credentials.credentials.encode("utf-8")).hexdigest()
    with _database_connection() as connection:
        row = connection.execute(
            """
            SELECT users.*
            FROM sessions
            JOIN users ON users.id = sessions.user_id
            WHERE sessions.token_hash = ? AND sessions.expires_at > ?
            """,
            (token_hash, _utc_now().isoformat()),
        ).fetchone()
    if row is None or not row["is_active"]:
        raise _unauthorized()
    return _public_user(row)


def require_admin(current_user: Annotated[dict, Depends(get_current_user)]) -> dict:
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Accès réservé aux administrateurs.")
    return current_user


def _ensure_another_active_admin(
    connection: sqlite3.Connection, user_id: str
) -> None:
    remaining_admins = connection.execute(
        """
        SELECT COUNT(*) FROM users
        WHERE role = 'admin' AND is_active = 1 AND id != ?
        """,
        (user_id,),
    ).fetchone()[0]
    if remaining_admins == 0:
        raise HTTPException(
            status_code=409,
            detail="Impossible de désactiver ou rétrograder le dernier administrateur actif.",
        )


@app.post("/api/auth/login")
def login(request: LoginRequest) -> dict:
    with _database_connection() as connection:
        row = connection.execute(
            "SELECT * FROM users WHERE email = ? COLLATE NOCASE",
            (request.email,),
        ).fetchone()
        if row is None or not row["is_active"] or not _verify_password(
            request.password, row["password_hash"]
        ):
            raise HTTPException(status_code=401, detail="E-mail ou mot de passe incorrect.")

        token = secrets.token_urlsafe(32)
        expires_at = _utc_now() + SESSION_DURATION
        connection.execute(
            "INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)",
            (hashlib.sha256(token.encode("utf-8")).hexdigest(), row["id"], expires_at.isoformat()),
        )

    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_at": expires_at.isoformat(),
        "user": _public_user(row),
    }


@app.get("/api/auth/me")
def get_my_account(current_user: Annotated[dict, Depends(get_current_user)]) -> dict:
    return current_user


@app.delete("/api/auth/logout", status_code=204)
def logout(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    _: Annotated[dict, Depends(get_current_user)],
) -> None:
    if credentials is not None:
        token_hash = hashlib.sha256(credentials.credentials.encode("utf-8")).hexdigest()
        with _database_connection() as connection:
            connection.execute("DELETE FROM sessions WHERE token_hash = ?", (token_hash,))


@app.patch("/api/users/me")
def update_my_account(
    update: UserProfileUpdate,
    current_user: Annotated[dict, Depends(get_current_user)],
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> dict:
    fields = update.model_dump(exclude_unset=True)
    if not fields:
        raise HTTPException(status_code=422, detail="Aucune modification fournie.")
    if any(value is None for key, value in fields.items() if key != "password"):
        raise HTTPException(status_code=422, detail="Les champs du compte ne peuvent pas être vides.")

    assignments = []
    values = []
    for field in ("display_name", "email"):
        if field in fields:
            assignments.append(f"{field} = ?")
            values.append(fields[field])
    if fields.get("password"):
        assignments.append("password_hash = ?")
        values.append(_hash_password(fields["password"]))
    assignments.append("updated_at = ?")
    values.extend((_utc_now().isoformat(), current_user["id"]))

    try:
        with _database_connection() as connection:
            connection.execute(
                f"UPDATE users SET {', '.join(assignments)} WHERE id = ?", values
            )
            if fields.get("password") and credentials is not None:
                token_hash = hashlib.sha256(
                    credentials.credentials.encode("utf-8")
                ).hexdigest()
                connection.execute(
                    "DELETE FROM sessions WHERE user_id = ? AND token_hash != ?",
                    (current_user["id"], token_hash),
                )
            row = connection.execute(
                "SELECT * FROM users WHERE id = ?", (current_user["id"],)
            ).fetchone()
    except sqlite3.IntegrityError as error:
        raise HTTPException(status_code=409, detail="Cette adresse e-mail est déjà utilisée.") from error
    return _public_user(row)


@app.get("/api/admin/users")
def list_users(_: Annotated[dict, Depends(require_admin)]) -> list[dict]:
    with _database_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM users ORDER BY display_name COLLATE NOCASE, email COLLATE NOCASE"
        ).fetchall()
    return [_public_user(row) for row in rows]


@app.post("/api/admin/users", status_code=201)
def create_user(
    request: UserCreate,
    _: Annotated[dict, Depends(require_admin)],
) -> dict:
    user_id = str(uuid4())
    now = _utc_now().isoformat()
    try:
        with _database_connection() as connection:
            connection.execute(
                """
                INSERT INTO users (id, display_name, email, password_hash, role, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    request.display_name,
                    request.email,
                    _hash_password(request.password),
                    request.role,
                    now,
                    now,
                ),
            )
            row = connection.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    except sqlite3.IntegrityError as error:
        raise HTTPException(status_code=409, detail="Cette adresse e-mail est déjà utilisée.") from error
    return _public_user(row)


@app.patch("/api/admin/users/{user_id}")
def update_user(
    user_id: str,
    update: AdminUserUpdate,
    _: Annotated[dict, Depends(require_admin)],
) -> dict:
    fields = update.model_dump(exclude_unset=True)
    if not fields:
        raise HTTPException(status_code=422, detail="Aucune modification fournie.")
    if any(value is None for key, value in fields.items() if key != "password"):
        raise HTTPException(status_code=422, detail="Les champs du compte ne peuvent pas être vides.")

    assignments = []
    values = []
    for field in ("display_name", "email", "role", "is_active"):
        if field in fields:
            assignments.append(f"{field} = ?")
            values.append(int(fields[field]) if field == "is_active" else fields[field])
    if fields.get("password"):
        assignments.append("password_hash = ?")
        values.append(_hash_password(fields["password"]))
    assignments.append("updated_at = ?")
    values.append(_utc_now().isoformat())
    values.append(user_id)

    try:
        with _database_connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            existing = connection.execute(
                "SELECT * FROM users WHERE id = ?", (user_id,)
            ).fetchone()
            if existing is None:
                raise HTTPException(status_code=404, detail="Compte introuvable.")
            next_role = fields.get("role", existing["role"])
            next_active = fields.get("is_active", bool(existing["is_active"]))
            if (
                existing["role"] == "admin"
                and existing["is_active"]
                and (next_role != "admin" or not next_active)
            ):
                _ensure_another_active_admin(connection, user_id)
            connection.execute(
                f"UPDATE users SET {', '.join(assignments)} WHERE id = ?", values
            )
            if (
                "password" in fields
                or "role" in fields
                or "is_active" in fields
            ):
                connection.execute("DELETE FROM sessions WHERE user_id = ?", (user_id,))
            row = connection.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    except sqlite3.IntegrityError as error:
        raise HTTPException(status_code=409, detail="Cette adresse e-mail est déjà utilisée.") from error
    return _public_user(row)


def _get_service(service_id: str) -> dict:
    for service in SERVICES:
        if service["id"] == service_id:
            return service
    raise HTTPException(status_code=404, detail="Prestation inconnue.")


def _parse_time(value: str) -> time:
    try:
        return datetime.strptime(value, "%H:%M").time()
    except ValueError as error:
        raise HTTPException(status_code=422, detail="Heure invalide.") from error


def _valid_start_times(service: dict, appointment_date: date) -> tuple[str, ...]:
    if appointment_date < date.today():
        return ()

    weekday = appointment_date.isoweekday()
    if service["id"] == "pneus":
        if weekday != 6 or appointment_date.month not in SEASONAL_MONTHS:
            return ()
        return TYRE_STARTS

    if weekday > 5:
        return ()

    duration = service["duration_minutes"]
    valid_starts = []
    for value in REGULAR_STARTS:
        start = datetime.combine(appointment_date, _parse_time(value))
        end = start + timedelta(minutes=duration)
        morning_end = datetime.combine(appointment_date, time(12, 0))
        afternoon_start = datetime.combine(appointment_date, time(13, 0))
        closing_time = datetime.combine(appointment_date, time(17, 0))
        if end <= morning_end or (start >= afternoon_start and end <= closing_time):
            valid_starts.append(value)
    return tuple(valid_starts)


def _has_capacity(
    connection: sqlite3.Connection,
    service: dict,
    appointment_date: date,
    start_time: str,
) -> bool:
    capacity = 2 if service["id"] == "pneus" else 4
    requested_start = datetime.combine(appointment_date, _parse_time(start_time))
    requested_end = requested_start + timedelta(minutes=service["duration_minutes"])
    rows = connection.execute(
        """
        SELECT start_time, duration_minutes
        FROM reservations
        WHERE appointment_date = ? AND status IN (?, ?)
        """,
        (appointment_date.isoformat(), *ACTIVE_STATUSES),
    ).fetchall()

    overlapping_reservations = 0
    for row in rows:
        existing_start = datetime.combine(appointment_date, _parse_time(row["start_time"]))
        existing_end = existing_start + timedelta(minutes=row["duration_minutes"])
        if existing_start < requested_end and requested_start < existing_end:
            overlapping_reservations += 1

    return overlapping_reservations < capacity


def _reservation_dict(row: sqlite3.Row) -> dict:
    return dict(row)


@app.get("/api/services")
def list_services() -> list[dict]:
    return list(SERVICES)


@app.get("/api/availability")
def get_availability(
    service_id: str = Query(min_length=1),
    appointment_date: date = Query(),
) -> dict:
    service = _get_service(service_id)
    start_times = _valid_start_times(service, appointment_date)
    reason = None
    if not start_times:
        if appointment_date < date.today():
            reason = "La date choisie est passée."
        elif service_id == "pneus":
            reason = "Les pneus sont proposés le samedi, en mars, avril, octobre et novembre."
        elif appointment_date.isoweekday() == 6:
            reason = "Le samedi matin est réservé aux prestations pneus."
        elif appointment_date.isoweekday() == 7:
            reason = "Le garage est fermé le dimanche."
        else:
            reason = "Aucun créneau disponible ce jour."

    with _database_connection() as connection:
        slots = [
            {
                "time": start_time,
                "available": _has_capacity(connection, service, appointment_date, start_time),
            }
            for start_time in start_times
        ]

    return {
        "service_id": service_id,
        "appointment_date": appointment_date.isoformat(),
        "slots": slots,
        "message": reason,
    }


@app.get("/api/reservations")
def list_reservations(_: Annotated[dict, Depends(require_admin)]) -> list[dict]:
    with _database_connection() as connection:
        rows = connection.execute(
            """
            SELECT *
            FROM reservations
            ORDER BY appointment_date, start_time, created_at
            """
        ).fetchall()
    return [_reservation_dict(row) for row in rows]


@app.post("/api/reservations", status_code=201)
def create_reservation(request: ReservationCreate) -> dict:
    service = _get_service(request.service_id)
    valid_starts = _valid_start_times(service, request.appointment_date)
    if request.time not in valid_starts:
        raise HTTPException(
            status_code=422,
            detail="Ce créneau ne respecte pas les horaires de cette prestation.",
        )

    reservation_id = f"GL-{uuid4().hex[:10].upper()}"
    status = "pending" if service["duration_minutes"] > 60 else "confirmed"
    with _database_connection() as connection:
        connection.execute("BEGIN IMMEDIATE")
        if not _has_capacity(connection, service, request.appointment_date, request.time):
            raise HTTPException(status_code=409, detail="Ce créneau vient d'être complet.")
        connection.execute(
            """
            INSERT INTO reservations (
                id, service_id, service_name, price, duration_minutes,
                appointment_date, start_time, first_name, last_name, phone,
                vehicle_make, vehicle_model, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                reservation_id,
                service["id"],
                service["name"],
                service["price"],
                service["duration_minutes"],
                request.appointment_date.isoformat(),
                request.time,
                request.first_name.strip(),
                request.last_name.strip(),
                request.phone.strip(),
                request.vehicle_make.strip(),
                request.vehicle_model.strip(),
                status,
            ),
        )
        row = connection.execute(
            "SELECT * FROM reservations WHERE id = ?", (reservation_id,)
        ).fetchone()

    return _reservation_dict(row)


@app.patch("/api/reservations/{reservation_id}/status")
def update_reservation_status(
    reservation_id: str,
    update: ReservationStatusUpdate,
    _: Annotated[dict, Depends(require_admin)],
) -> dict:
    allowed_transitions = {
        "pending": {"confirmed", "rejected"},
        "confirmed": {"cancelled"},
    }
    with _database_connection() as connection:
        connection.execute("BEGIN IMMEDIATE")
        row = connection.execute(
            "SELECT * FROM reservations WHERE id = ?", (reservation_id,)
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Réservation introuvable.")
        if update.status not in allowed_transitions.get(row["status"], set()):
            raise HTTPException(
                status_code=409,
                detail=f"Transition impossible depuis le statut « {row['status']} ».",
            )
        connection.execute(
            "UPDATE reservations SET status = ? WHERE id = ?",
            (update.status, reservation_id),
        )
        updated_row = connection.execute(
            "SELECT * FROM reservations WHERE id = ?", (reservation_id,)
        ).fetchone()

    return _reservation_dict(updated_row)
