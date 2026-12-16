from datetime import date, timedelta

from fastapi.testclient import TestClient
import pytest

from garagelambert import api


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(api, "DATABASE_PATH", tmp_path / "garage-test.sqlite3")
    monkeypatch.setenv("GARAGE_ADMIN_EMAIL", "admin@garage.test")
    monkeypatch.setenv("GARAGE_ADMIN_PASSWORD", "garage-admin-test-password")
    with TestClient(api.app) as test_client:
        login = test_client.post(
            "/api/auth/login",
            json={"email": "admin@garage.test", "password": "garage-admin-test-password"},
        )
        test_client.headers["Authorization"] = f"Bearer {login.json()['access_token']}"
        yield test_client


def next_weekday() -> date:
    candidate = date.today() + timedelta(days=1)
    while candidate.isoweekday() > 5:
        candidate += timedelta(days=1)
    return candidate


def reservation_payload(service_id: str, appointment_date: date, start_time: str = "08:00") -> dict:
    return {
        "service_id": service_id,
        "appointment_date": appointment_date.isoformat(),
        "time": start_time,
        "first_name": "Camille",
        "last_name": "Demo",
        "phone": "0812345678",
        "vehicle_make": "Volvo",
        "vehicle_model": "240",
    }


def next_seasonal_saturday() -> date:
    candidate = date.today() + timedelta(days=1)
    for _ in range(370):
        if candidate.isoweekday() == 6 and candidate.month in api.SEASONAL_MONTHS:
            return candidate
        candidate += timedelta(days=1)
    raise AssertionError("No seasonal Saturday found in the next year.")


def test_catalogue_returns_demo_services(client):
    response = client.get("/api/services")

    assert response.status_code == 200
    assert {service["id"] for service in response.json()} == {
        "vidange",
        "entretien-complet",
        "pneus",
        "diagnostic",
    }


def test_admin_login_and_user_management_permissions(client):
    created = client.post(
        "/api/admin/users",
        json={
            "display_name": "Mécanicien Demo",
            "email": "mechanic@garage.test",
            "password": "mechanic-test-password",
            "role": "user",
        },
    )
    assert created.status_code == 201
    user = created.json()
    assert "password_hash" not in user
    assert len(client.get("/api/admin/users").json()) == 2
    admin_edit = client.patch(
        f"/api/admin/users/{user['id']}",
        json={"display_name": "Mécano modifié par admin"},
    )
    assert admin_edit.status_code == 200
    assert admin_edit.json()["display_name"] == "Mécano modifié par admin"

    user_login = client.post(
        "/api/auth/login",
        json={"email": "MECHANIC@GARAGE.TEST", "password": "mechanic-test-password"},
    )
    user_headers = {"Authorization": f"Bearer {user_login.json()['access_token']}"}

    assert user_login.status_code == 200
    assert client.get("/api/admin/users", headers=user_headers).status_code == 403
    assert client.get("/api/reservations", headers=user_headers).status_code == 403
    updated = client.patch(
        "/api/users/me",
        headers=user_headers,
        json={"display_name": "Mécanicien Modifié"},
    )
    assert updated.status_code == 200
    assert updated.json()["display_name"] == "Mécanicien Modifié"
    assert updated.json()["role"] == "user"
    privilege_escalation = client.patch(
        "/api/users/me",
        headers=user_headers,
        json={"role": "admin"},
    )
    assert privilege_escalation.status_code == 422


def test_admin_can_update_accounts_but_cannot_remove_last_active_admin(client):
    admin = client.get("/api/auth/me").json()
    response = client.patch(
        f"/api/admin/users/{admin['id']}",
        json={"role": "user"},
    )

    assert response.status_code == 409


def test_password_change_keeps_current_session_and_revokes_other_sessions(client):
    created = client.post(
        "/api/admin/users",
        json={
            "display_name": "Compte Demo",
            "email": "account@garage.test",
            "password": "old-password-for-test",
        },
    ).json()
    first_login = client.post(
        "/api/auth/login",
        json={"email": created["email"], "password": "old-password-for-test"},
    ).json()
    second_login = client.post(
        "/api/auth/login",
        json={"email": created["email"], "password": "old-password-for-test"},
    ).json()
    current_headers = {"Authorization": f"Bearer {first_login['access_token']}"}
    old_headers = {"Authorization": f"Bearer {second_login['access_token']}"}

    changed = client.patch(
        "/api/users/me",
        headers=current_headers,
        json={"password": "new-password-for-test"},
    )

    assert changed.status_code == 200
    assert client.get("/api/auth/me", headers=current_headers).status_code == 200
    assert client.get("/api/auth/me", headers=old_headers).status_code == 401
    assert client.post(
        "/api/auth/login",
        json={"email": created["email"], "password": "new-password-for-test"},
    ).status_code == 200


def test_protected_reservations_require_an_admin(client):
    client.headers.pop("Authorization")

    assert client.get("/api/reservations").status_code == 401


def test_booking_is_persisted_and_long_jobs_need_manual_validation(client):
    day = next_weekday()
    short_response = client.post(
        "/api/reservations", json=reservation_payload("vidange", day)
    )
    long_response = client.post(
        "/api/reservations",
        json=reservation_payload("entretien-complet", day, "09:30"),
    )

    assert short_response.status_code == 201
    assert short_response.json()["status"] == "confirmed"
    assert long_response.status_code == 201
    assert long_response.json()["status"] == "pending"
    assert len(client.get("/api/reservations").json()) == 2


def test_four_overlapping_regular_jobs_fill_the_reservable_capacity(client):
    day = next_weekday()
    for _ in range(4):
        response = client.post(
            "/api/reservations", json=reservation_payload("vidange", day)
        )
        assert response.status_code == 201

    availability = client.get(
        "/api/availability",
        params={"service_id": "vidange", "appointment_date": day.isoformat()},
    ).json()
    fully_booked = next(slot for slot in availability["slots"] if slot["time"] == "08:00")
    fifth_booking = client.post(
        "/api/reservations", json=reservation_payload("vidange", day)
    )

    assert fully_booked["available"] is False
    assert fifth_booking.status_code == 409


def test_pending_reservations_consume_capacity_until_refused(client):
    day = next_weekday()
    pending = []
    for _ in range(4):
        response = client.post(
            "/api/reservations",
            json=reservation_payload("entretien-complet", day),
        )
        pending.append(response.json())

    fifth_booking = client.post(
        "/api/reservations",
        json=reservation_payload("entretien-complet", day),
    )
    client.patch(
        f"/api/reservations/{pending[0]['id']}/status",
        json={"status": "rejected"},
    )
    available_after_refusal = client.get(
        "/api/availability",
        params={"service_id": "entretien-complet", "appointment_date": day.isoformat()},
    ).json()

    assert fifth_booking.status_code == 409
    assert next(slot for slot in available_after_refusal["slots"] if slot["time"] == "08:00")[
        "available"
    ] is True


def test_refusing_a_pending_job_releases_capacity_and_status_transitions_are_guarded(client):
    day = next_weekday()
    first = client.post(
        "/api/reservations",
        json=reservation_payload("entretien-complet", day),
    ).json()
    rejected = client.patch(
        f"/api/reservations/{first['id']}/status",
        json={"status": "rejected"},
    )
    second = client.post(
        "/api/reservations",
        json=reservation_payload("entretien-complet", day),
    )
    invalid_transition = client.patch(
        f"/api/reservations/{first['id']}/status",
        json={"status": "confirmed"},
    )

    assert rejected.json()["status"] == "rejected"
    assert second.status_code == 201
    assert invalid_transition.status_code == 409


def test_tyre_service_only_offers_seasonal_saturday_mornings(client):
    day = next_seasonal_saturday()
    availability = client.get(
        "/api/availability",
        params={"service_id": "pneus", "appointment_date": day.isoformat()},
    ).json()
    wrong_day = client.get(
        "/api/availability",
        params={"service_id": "pneus", "appointment_date": next_weekday().isoformat()},
    ).json()

    assert [slot["time"] for slot in availability["slots"]] == list(api.TYRE_STARTS)
    assert wrong_day["slots"] == []
