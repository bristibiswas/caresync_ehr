import api from "./client";

export async function fetchDoctors() {
  const { data } = await api.get("/doctors", { params: { page_size: 100 } });
  return data.items ?? [];
}

export async function fetchDoctorsPage({ page = 1, pageSize = 20 } = {}) {
  const { data } = await api.get("/doctors", {
    params: { page, page_size: pageSize },
  });
  return data;
}

export async function createDoctor(payload) {
  const { data } = await api.post("/doctors", payload);
  return data;
}
