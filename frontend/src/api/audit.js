import api from "./client";

export async function fetchAuditLogs({
  userId,
  action,
  entityType,
  page = 1,
  pageSize = 20,
} = {}) {
  const params = { page, page_size: pageSize };
  // only send filters that have a value; an empty string would filter for "empty"
  if (userId) params.user_id = Number(userId);
  if (action) params.action = action.trim();
  if (entityType) params.entity_type = entityType.trim();

  const { data } = await api.get("/audit-logs", { params });
  return data;
}
