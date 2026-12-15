import pytest

from tests.conftest import API


@pytest.fixture
def encounter(client, doctor, patient):
    response = client.post(
        f"{API}/encounters",
        headers=doctor["headers"],
        json={"patient_id": patient["id"], "chief_complaint": "Fever for three days"},
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_full_clinical_flow(client, admin_headers, doctor, patient, encounter):
    medicine = client.post(
        f"{API}/medicines",
        headers=admin_headers,
        json={"name": "Paracetamol", "strength": "500 mg", "form": "tablet"},
    )
    assert medicine.status_code == 201
    eid = encounter["id"]
    headers = doctor["headers"]

    diagnosis = client.post(
        f"{API}/encounters/{eid}/diagnoses",
        headers=headers,
        json={"icd_code": "R50.9", "description": "Fever, unspecified"},
    )
    assert diagnosis.status_code == 201

    prescription = client.post(
        f"{API}/encounters/{eid}/prescriptions",
        headers=headers,
        json={
            "items": [
                {
                    "medicine_id": medicine.json()["id"],
                    "dosage": "500 mg",
                    "frequency": "3 times a day",
                    "duration_days": 5,
                }
            ]
        },
    )
    assert prescription.status_code == 201

    body = client.get(f"{API}/encounters/{eid}", headers=headers).json()
    assert len(body["diagnoses"]) == 1
    assert body["prescriptions"][0]["items"][0]["medicine"]["name"] == "Paracetamol"

    history = client.get(f"{API}/encounters?patient_id={patient['id']}", headers=headers).json()
    assert history["total"] == 1


def test_unknown_medicine_is_404(client, doctor, encounter):
    response = client.post(
        f"{API}/encounters/{encounter['id']}/prescriptions",
        headers=doctor["headers"],
        json={
            "items": [
                {"medicine_id": 9999, "dosage": "1", "frequency": "daily", "duration_days": 3}
            ]
        },
    )
    assert response.status_code == 404


def test_receptionist_cannot_read_clinical_data(client, receptionist_headers, encounter):
    response = client.get(f"{API}/encounters/{encounter['id']}", headers=receptionist_headers)
    assert response.status_code == 403


def test_only_treating_doctor_can_write(client, other_doctor, encounter):
    response = client.post(
        f"{API}/encounters/{encounter['id']}/diagnoses",
        headers=other_doctor["headers"],
        json={"description": "Something else"},
    )
    assert response.status_code == 403


def test_admin_can_read_but_not_write(client, admin_headers, encounter):
    eid = encounter["id"]
    assert client.get(f"{API}/encounters/{eid}", headers=admin_headers).status_code == 200
    write = client.post(
        f"{API}/encounters/{eid}/diagnoses", headers=admin_headers, json={"description": "Nope"}
    )
    assert write.status_code == 403


def test_one_encounter_per_appointment(client, receptionist_headers, doctor, patient):
    from tests.conftest import future_slot

    appointment = client.post(
        f"{API}/appointments",
        headers=receptionist_headers,
        json={"patient_id": patient["id"], "doctor_id": doctor["id"], "start_time": future_slot()},
    ).json()
    payload = {
        "patient_id": patient["id"],
        "appointment_id": appointment["id"],
        "chief_complaint": "Follow-up visit",
    }
    first = client.post(f"{API}/encounters", headers=doctor["headers"], json=payload)
    second = client.post(f"{API}/encounters", headers=doctor["headers"], json=payload)
    assert first.status_code == 201
    assert second.status_code == 409