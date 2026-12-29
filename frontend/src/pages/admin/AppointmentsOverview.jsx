import { useMemo, useState } from "react";
import {
  useMutation,
  useQuery,
  useQueryClient,
  keepPreviousData,
} from "@tanstack/react-query";
import {
  fetchAppointments,
  updateAppointmentStatus,
} from "../../api/appointments";
import { fetchDoctors } from "../../api/doctors";
import Pagination from "../../components/Pagination";
import { useToast } from "../../components/ToastContext";

const PAGE_SIZE = 20;
const STATUSES = [
  "scheduled",
  "checked_in",
  "completed",
  "cancelled",
  "no_show",
];

export default function AppointmentsOverview() {
  const queryClient = useQueryClient();
  const [date, setDate] = useState("");
  const [doctorId, setDoctorId] = useState("");
  const [status, setStatus] = useState("");
  const [page, setPage] = useState(1);
  const [actionError, setActionError] = useState("");

  const { data: doctors } = useQuery({
    queryKey: ["doctors"],
    queryFn: fetchDoctors,
  });

  const doctorById = useMemo(() => {
    const map = {};
    (doctors ?? []).forEach((d) => {
      map[d.id] = `Dr. ${d.first_name} ${d.last_name}`;
    });
    return map;
  }, [doctors]);

  const params = { page, page_size: PAGE_SIZE };
  if (doctorId) params.doctor_id = Number(doctorId);
  if (status) params.status = status;
  if (date) {
    params.start_from = new Date(`${date}T00:00:00`).toISOString();
    params.start_to = new Date(`${date}T23:59:59`).toISOString();
  }

  const { data, isLoading, isError } = useQuery({
    queryKey: ["appointments", "admin", params],
    queryFn: () => fetchAppointments(params),
    placeholderData: keepPreviousData,
  });

  const cancel = useMutation({
    mutationFn: (id) => updateAppointmentStatus(id, "cancelled"),

    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ["appointments"],
      });

      toast.success("Appointment cancelled");
    },

    onError: () => {
      setActionError("Could not cancel this appointment.");
      toast.error("Could not cancel this appointment.");
    },
  });

  // any filter change goes back to page 1
  const onFilter = (setter) => (e) => {
    setter(e.target.value);
    setPage(1);
  };

  const appointments = data?.items ?? [];

  return (
    <div>
      <h2>Appointments</h2>

      <div>
        <label htmlFor="f-date">Date</label>
        <input
          id="f-date"
          type="date"
          value={date}
          onChange={onFilter(setDate)}
        />

        <label htmlFor="f-doctor">Doctor</label>
        <select id="f-doctor" value={doctorId} onChange={onFilter(setDoctorId)}>
          <option value="">All doctors</option>
          {doctors?.map((d) => (
            <option key={d.id} value={d.id}>
              Dr. {d.first_name} {d.last_name}
            </option>
          ))}
        </select>

        <label htmlFor="f-status">Status</label>
        <select id="f-status" value={status} onChange={onFilter(setStatus)}>
          <option value="">All statuses</option>
          {STATUSES.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
      </div>

      {actionError && <p className="form-error">{actionError}</p>}
      {isLoading && <p>Loading appointments...</p>}
      {isError && <p>Failed to load appointments.</p>}

      {!isLoading && !isError && (
        <>
          <table>
            <thead>
              <tr>
                <th>When</th>
                <th>Patient ID</th>
                <th>Doctor</th>
                <th>Reason</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {appointments.map((a) => (
                <tr key={a.id}>
                  <td>{new Date(a.start_time).toLocaleString()}</td>
                  <td>{a.patient_id}</td>
                  <td>{doctorById[a.doctor_id] ?? `Doctor #${a.doctor_id}`}</td>
                  <td>{a.reason ?? "—"}</td>
                  <td>{a.status}</td>
                  <td>
                    {(a.status === "scheduled" ||
                      a.status === "checked_in") && (
                      <button
                        disabled={cancel.isPending}
                        onClick={() => {
                          if (window.confirm("Cancel this appointment?")) {
                            setActionError("");
                            cancel.mutate(a.id);
                          }
                        }}
                      >
                        Cancel
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {appointments.length === 0 && (
            <p>No appointments match these filters.</p>
          )}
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
