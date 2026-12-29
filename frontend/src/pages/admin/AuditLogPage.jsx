import { useState } from "react";
import { useQuery, keepPreviousData } from "@tanstack/react-query";
import { fetchAuditLogs } from "../../api/audit";
import Pagination from "../../components/Pagination";

const PAGE_SIZE = 20;
const EMPTY = { userId: "", action: "", entityType: "" };

export default function AuditLogPage() {
  const [form, setForm] = useState(EMPTY); // what's typed
  const [applied, setApplied] = useState(EMPTY); // what's sent to the server
  const [page, setPage] = useState(1);

  const { data, isLoading, isError } = useQuery({
    queryKey: ["audit-logs", applied, page],
    queryFn: () => fetchAuditLogs({ ...applied, page, pageSize: PAGE_SIZE }),
    placeholderData: keepPreviousData,
  });

  const change = (field) => (e) =>
    setForm((f) => ({ ...f, [field]: e.target.value }));

  const apply = (e) => {
    e.preventDefault();
    setApplied(form);
    setPage(1);
  };

  const clear = () => {
    setForm(EMPTY);
    setApplied(EMPTY);
    setPage(1);
  };

  const logs = data?.items ?? [];

  return (
    <div>
      <h2>Audit log</h2>

      <form onSubmit={apply}>
        <label htmlFor="a-action">Action</label>
        <input
          id="a-action"
          placeholder="e.g. patient.view"
          value={form.action}
          onChange={change("action")}
        />

        <label htmlFor="a-entity">Entity type</label>
        <input
          id="a-entity"
          placeholder="e.g. patient"
          value={form.entityType}
          onChange={change("entityType")}
        />

        <label htmlFor="a-user">User ID</label>
        <input
          id="a-user"
          type="number"
          value={form.userId}
          onChange={change("userId")}
        />

        <button type="submit">Apply</button>
        <button type="button" onClick={clear}>
          Clear
        </button>
      </form>

      {isLoading && <p>Loading audit log...</p>}
      {isError && <p>Failed to load audit log.</p>}

      {!isLoading && !isError && (
        <>
          <table>
            <thead>
              <tr>
                <th>Time</th>
                <th>User</th>
                <th>Action</th>
                <th>Entity</th>
                <th>IP</th>
                <th>Details</th>
              </tr>
            </thead>
            <tbody>
              {logs.map((l) => (
                <tr key={l.id}>
                  <td>{new Date(l.created_at).toLocaleString()}</td>
                  <td>{l.user_id ?? "—"}</td>
                  <td>{l.action}</td>
                  <td>
                    {l.entity_type}
                    {l.entity_id ? ` #${l.entity_id}` : ""}
                  </td>
                  <td>{l.ip_address ?? "—"}</td>
                  <td>{l.details ? JSON.stringify(l.details) : "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {logs.length === 0 && <p>No entries match these filters.</p>}
          <Pagination
            page={page}
            total={data?.total}
            pageSize={PAGE_SIZE}
            onChange={setPage}
          />
        </>
      )}
    </div>
  );
}
