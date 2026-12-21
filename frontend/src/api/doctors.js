import api from "./client";

export async function fetchDoctors() {
  const { data } = await api.get("/doctors");
  return data;
}
