import api from "./client";

export async function fetchPatients({ search = "", page = 1, pageSize = 20 } = {}) {
  const { data } = await api.get("/patients", {
    params: { search, page, page_size: pageSize },
  });
  return data;
}