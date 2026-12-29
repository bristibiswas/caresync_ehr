import api from "./client";

export async function fetchPatients({
  q: search = "",
  page = 1,
  pageSize = 20,
} = {}) {
  const { data } = await api.get("/patients", {
    params: { q: search, page, page_size: pageSize },
  });
  return data;
}

export async function createPatient(patientData) {
  const { data } = await api.post("/patients", patientData);
  return data;
}

export async function fetchPatient(id) {
  const { data } = await api.get(`/patients/${id}`);
  return data;
}
