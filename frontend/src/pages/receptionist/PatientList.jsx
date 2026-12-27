import { useState, useEffect } from "react";
import { useQuery, keepPreviousData } from "@tanstack/react-query";
import { fetchPatients } from "../../api/patients";

export default function PatientList({ onBook }) {
  const [searchInput, setSearchInput] = useState("");
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const pageSize = 20;

  // Debounce the search box so we're not firing a request on every keystroke
  useEffect(() => {
    const timeout = setTimeout(() => {
      setSearch(searchInput);
      setPage(1); // a new search always starts back at page 1
    }, 500);
    return () => clearTimeout(timeout);
  }, [searchInput]);

  const { data, isLoading, isError, isPlaceholderData } = useQuery({
    queryKey: ["patients", search, page],
    queryFn: () => fetchPatients({ q: search, page, pageSize }),
    placeholderData: keepPreviousData, // keeps showing the old page while the new one loads
  });

  if (isLoading) return <p>Loading patients...</p>;
  if (isError) return <p>Failed to load patients.</p>;

  const patients = data?.items ?? [];
  const totalPages = Math.max(1, Math.ceil((data?.total ?? 0) / pageSize));

  return (
    <div>
      <h2>Patients</h2>

      <input
        type="text"
        placeholder="Search by name or MRN..."
        value={searchInput}
        onChange={(e) => setSearchInput(e.target.value)}
      />

      <table>
        <thead>
          <tr>
            <th>MRN</th>
            <th>Name</th>
            <th>Date of Birth</th>
            <th>Phone</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {patients.map((p) => (
            <tr key={p.id}>
              <td>{p.mrn}</td>
              <td>
                {p.first_name} {p.last_name}
              </td>
              <td>{p.date_of_birth}</td>
              <td>{p.phone}</td>
              <td>
                <button onClick={() => onBook(p)}>Book Appointment</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      <div className="pagination">
        <button disabled={page === 1} onClick={() => setPage((p) => p - 1)}>
          Previous
        </button>
        <span>
          Page {page} of {totalPages}
        </span>
        <button
          disabled={isPlaceholderData || page >= totalPages}
          onClick={() => setPage((p) => p + 1)}
        >
          Next
        </button>
      </div>
    </div>
  );
}
