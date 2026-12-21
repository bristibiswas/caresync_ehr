import api from "./client";

export async function createAppointment(payload) {
  const { data } = await api.post("/appointments", payload);
  return data;
}

export async function fetchAppointments(params = {}) {
  const { data } = await api.get("/appointments", { params });
  return data;
}

export async function updateAppointmentStatus(id, status) {
  const { data } = await api.patch(`/appointments/${id}/status`, { status });
  return data;
}
