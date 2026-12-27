import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useMemo, useState } from "react";
import { useToast } from "../../components/ToastContext";
import {
  fetchAppointments,
  updateAppointmentStatus,
} from "../../api/appointments";
import { fetchDoctors } from "../../api/doctors";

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

export default function CheckInList() {
  const queryClient = useQueryClient();
  const [actionError, setActionError] = useState("");
  const { start_from, start_to } = useMemo(getTodayRange, []);

  const {
    data: appointmentsData,
    isLoading,
    isError,
  } = useQuery({
    queryKey: ["appointments", "today-scheduled"],
    queryFn: () =>
      fetchAppointments({
        status: "scheduled",
        start_from,
        start_to,
        page: 1,
        page_size: 100,
      }),
  });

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

  const mutation = useMutation({
    mutationFn: ({ id, status }) => updateAppointmentStatus(id, status),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["appointments"] });
      toast.success("Patient checked in");
    },
    onError: () => {
      setActionError(
        "Something went wrong checking in this appointment. Please try again.",
      );
    },
  });

  if (isLoading) return <p>Loading today's appointments...</p>;
  if (isError) return <p>Failed to load appointments.</p>;

  const appointments = appointmentsData?.items ?? [];

  return (
    <div>
      <h2>Today's Appointments — Check-In</h2>
      {actionError && <p className="form-error">{actionError}</p>}

      <table>
        <thead>
          <tr>
            <th>Time</th>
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
              <td>
                {new Date(a.start_time).toLocaleTimeString([], {
                  hour: "2-digit",
                  minute: "2-digit",
                })}
              </td>
              <td>{a.patient_id}</td>
              <td>{doctorById[a.doctor_id] ?? `Doctor #${a.doctor_id}`}</td>
              <td>{a.reason}</td>
              <td>{a.status}</td>
              <td>
                <button
                  disabled={mutation.isPending}
                  onClick={() => {
                    setActionError("");
                    mutation.mutate({ id: a.id, status: "checked_in" });
                  }}
                >
                  Check In
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      {appointments.length === 0 && <p>No scheduled appointments for today.</p>}
    </div>
  );
}
