from tests.conftest import API, PATIENT


def test_receptionist_registers_patient_with_mrn(client, receptionist_headers):
    response = client.post(f"{API}/patients", headers=receptionist_headers, json=PATIENT)
    assert response.status_code == 201
    assert response.json()["mrn"] == "MRN-001001"


def test_doctor_cannot_register_patient(client, doctor):
    response = client.post(f"{API}/patients", headers=doctor["headers"], json=PATIENT)
    assert response.status_code == 403


def test_doctor_can_read_patients(client, doctor, patient):
    response = client.get(f"{API}/patients", headers=doctor["headers"])
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_search_by_name(client, receptionist_headers, patient):
    hit = client.get(f"{API}/patients?q=nair", headers=receptionist_headers).json()
    miss = client.get(f"{API}/patients?q=zzz", headers=receptionist_headers).json()
    assert hit["total"] == 1
    assert miss["total"] == 0


def test_update_changes_only_sent_fields(client, receptionist_headers, patient):
    response = client.patch(
        f"{API}/patients/{patient['id']}", headers=receptionist_headers, json={"phone": "9111111111"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["phone"] == "9111111111"
    assert body["email"] == PATIENT["email"]  # untouched


def test_missing_patient_is_404(client, receptionist_headers):
    assert client.get(f"{API}/patients/9999", headers=receptionist_headers).status_code == 404


def test_invalid_data_is_422(client, receptionist_headers):
    bad_dob = {**PATIENT, "date_of_birth": "2999-01-01"}
    bad_gender = {**PATIENT, "gender": "unknown"}
    assert client.post(f"{API}/patients", headers=receptionist_headers, json=bad_dob).status_code == 422
    assert client.post(f"{API}/patients", headers=receptionist_headers, json=bad_gender).status_code == 422


def test_actions_are_audited(client, admin_headers, receptionist_headers, patient):
    client.get(f"{API}/patients/{patient['id']}", headers=receptionist_headers)
    logs = client.get(f"{API}/audit-logs", headers=admin_headers).json()
    actions = {row["action"] for row in logs["items"]}
    assert {"patient.create", "patient.view"} <= actions


def test_only_admin_reads_audit_log(client, doctor):
    assert client.get(f"{API}/audit-logs", headers=doctor["headers"]).status_code == 403