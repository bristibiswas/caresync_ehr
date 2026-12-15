from tests.conftest import API, future_slot


def book(client, headers, patient, doctor, start):
    return client.post(
        f"{API}/appointments",
        headers=headers,
        json={"patient_id": patient["id"], "doctor_id": doctor["id"], "start_time": start},
    )


def test_booking_works(client, receptionist_headers, patient, doctor):
    response = book(client, receptionist_headers, patient, doctor, future_slot())
    assert response.status_code == 201
    assert response.json()["status"] == "scheduled"


def test_double_booking_is_rejected(client, receptionist_headers, patient, doctor):
    slot = future_slot()
    assert book(client, receptionist_headers, patient, doctor, slot).status_code == 201
    second = book(client, receptionist_headers, patient, doctor, slot)
    assert second.status_code == 409
    assert second.json()["detail"] == (
        "This time slot is no longer available. Please select another slot."
    )


def test_same_slot_for_another_doctor_is_fine(
    client, receptionist_headers, patient, doctor, other_doctor
):
    slot = future_slot()
    assert book(client, receptionist_headers, patient, doctor, slot).status_code == 201
    assert book(client, receptionist_headers, patient, other_doctor, slot).status_code == 201


def test_cancelled_slot_can_be_rebooked(client, receptionist_headers, patient, doctor):
    slot = future_slot()
    first = book(client, receptionist_headers, patient, doctor, slot).json()
    cancel = client.patch(
        f"{API}/appointments/{first['id']}/status",
        headers=receptionist_headers,
        json={"status": "cancelled"},
    )
    assert cancel.status_code == 200
    assert book(client, receptionist_headers, patient, doctor, slot).status_code == 201


def test_cancelled_is_final(client, receptionist_headers, patient, doctor):
    appointment = book(client, receptionist_headers, patient, doctor, future_slot()).json()
    url = f"{API}/appointments/{appointment['id']}/status"
    client.patch(url, headers=receptionist_headers, json={"status": "cancelled"})
    response = client.patch(url, headers=receptionist_headers, json={"status": "completed"})
    assert response.status_code == 409


def test_slot_must_be_on_the_half_hour(client, receptionist_headers, patient, doctor):
    response = book(client, receptionist_headers, patient, doctor, future_slot(minute=15))
    assert response.status_code == 422


def test_past_slot_is_rejected(client, receptionist_headers, patient, doctor):
    response = book(client, receptionist_headers, patient, doctor, "2020-01-01T10:00:00+00:00")
    assert response.status_code == 422


def test_doctor_cannot_book(client, patient, doctor):
    assert book(client, doctor["headers"], patient, doctor, future_slot()).status_code == 403


def test_unknown_doctor_is_404(client, receptionist_headers, patient):
    response = book(client, receptionist_headers, patient, {"id": 9999}, future_slot())
    assert response.status_code == 404