import { useState } from "react";
import { useQuery, keepPreviousData } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { fetchPatientHistory } from "../../api/encounters";

export default function PatientHistory({ patientId }) {
  const [page, setPage] = useState(1);
  const pageSize = 10;

  const { data, isLoading, isError } = useQuery({
    queryKey: ["history", patientId, page],
    queryFn: () => fetchPatientHistory(patientId, { page, pageSize }),
    placeholderData: keepPreviousData,
  });

  if (isLoading) return <p>Loading history...</p>;
  if (isError) return <p>Failed to load history.</p>;

  const items = data?.items ?? [];
  const totalPages = Math.max(1, Math.ceil((data?.total ?? 0) / pageSize));

  return (
    <div>
      <h3>Previous visits</h3>
      {items.length === 0 ? (
        <p>No previous visits.</p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Date</th>
              <th>Complaint</th>
              <th>Diagnoses</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {items.map((e) => (
              <tr key={e.id}>
                <td>{new Date(e.visit_time).toLocaleDateString()}</td>
                <td>{e.chief_complaint}</td>
                <td>
                  {e.diagnoses.map((d) => d.description).join(", ") || "—"}
                </td>
                <td>
                  <Link to={`/doctor/encounters/${e.id}`}>Open</Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      <div className="pagination">
        <button disabled={page === 1} onClick={() => setPage((p) => p - 1)}>
          Previous
        </button>
        <span>
          Page {page} of {totalPages}
        </span>
        <button
          disabled={page >= totalPages}
          onClick={() => setPage((p) => p + 1)}
        >
          Next
        </button>
      </div>
    </div>
  );
}
