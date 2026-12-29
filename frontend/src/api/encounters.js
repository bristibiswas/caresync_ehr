import api from "./client";

export async function startEncounter(payload) {
  const { data } = await api.post("/encounters", payload);
  return data;
}

export async function fetchEncounter(id) {
  const { data } = await api.get(`/encounters/${id}`);
  return data;
}

export async function fetchPatientHistory(
  patientId,
  { page = 1, pageSize = 10 } = {},
) {
  const { data } = await api.get("/encounters", {
    params: { patient_id: patientId, page, page_size: pageSize },
  });
  return data;
}

export async function addDiagnosis(encounterId, payload) {
  const { data } = await api.post(
    `/encounters/${encounterId}/diagnoses`,
    payload,
  );
  return data;
}

export async function addPrescription(encounterId, payload) {
  const { data } = await api.post(
    `/encounters/${encounterId}/prescriptions`,
    payload,
  );
  return data;
}
