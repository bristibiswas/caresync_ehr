import api from "./client";

export async function fetchMedicines() {
  const { data } = await api.get("/medicines", { params: { page_size: 100 } });
  return data.items ?? [];
}
