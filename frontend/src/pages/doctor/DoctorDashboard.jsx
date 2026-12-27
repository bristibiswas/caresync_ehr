import { useMemo } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { useAuth } from "../../auth/AuthContext";
import { fetchAppointments } from "../../api/appointments";
import PatientName from "./PatientName";

function getTodayRange() {
  const now = new Date();
  const start = new Date(
    now.getFullYear(),
    now.getMonth(),
    now.getDate(),
    0,
    0,
    0,
  );
  const end = new Date(
    now.getFullYear(),
    now.getMonth(),
    now.getDate(),
    23,
    59,
    59,
  );
  return { start_from: start.toISOString(), start_to: end.toISOString() };
}

export default function DoctorDashboard() {
  const { user } = useAuth();
  const { start_from, start_to } = useMemo(getTodayRange, []);

  const { data, isLoading, isError } = useQuery({
    queryKey: ["appointments", "doctor-today", user.doctor_id],
    queryFn: () =>
      fetchAppointments({
        doctor_id: user.doctor_id,
        start_from,
        start_to,
        page: 1,
        page_size: 100,
      }),
    enabled: !!user.doctor_id,
    refetchInterval: 30000, // new check-ins appear without a manual refresh
  });

  if (!user.doctor_id) {
    return (
      <p className="form-error">
        Your account has no doctor profile. Ask an admin to create it.
      </p>
    );
  }
  if (isLoading) return <p>Loading today's appointments...</p>;
  if (isError) return <p>Failed to load appointments.</p>;

  const appointments = [...(data?.items ?? [])].sort(
    (a, b) => new Date(a.start_time) - new Date(b.start_time),
  );

  return (
    <div>
      <h2>Today's Appointments</h2>
      <table>
        <thead>
          <tr>
            <th>Time</th>
            <th>Patient</th>
            <th>Reason</th>
            <th>Status</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          {appointments.map((a) => (
            <tr key={a.id}>
              <td>
                {new Date(a.start_time).toLocaleTimeString([], {
                  hour: "2-digit",
                  minute: "2-digit",
                })}
              </td>
              <td>
                <PatientName id={a.patient_id} />
              </td>
              <td>{a.reason}</td>
              <td>{a.status}</td>
              <td>
                {a.status === "checked_in" && (
                  <Link to={`/doctor/start/${a.id}?patient=${a.patient_id}`}>
                    Start consultation
                  </Link>
                )}
                {a.status === "scheduled" && <span>Waiting for check-in</span>}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {appointments.length === 0 && <p>No appointments today.</p>}
    </div>
  );
}
