import { useForm } from "react-hook-form";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { fetchDoctors } from "../../api/doctors";
import { createAppointment } from "../../api/appointments";
import { useToast } from "../../components/ToastContext";

export default function BookAppointmentForm({ patient, onSuccess }) {
  const queryClient = useQueryClient();
  const [serverError, setServerError] = useState("");

  const { data: doctors, isLoading: loadingDoctors } = useQuery({
    queryKey: ["doctors"],
    queryFn: fetchDoctors,
  });

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm();

  const mutation = useMutation({
    mutationFn: createAppointment,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["appointments"] });
      toast.success("Appointment booked");
      onSuccess?.();
    },
    onError: (err) => {
      if (err.response?.status === 409) {
        setServerError(
          "That slot is already booked for this doctor. Please choose another.",
        );
      } else if (err.response?.status === 422) {
        setServerError(
          "Please check the date/time — it must be a future slot on the hour or half-hour.",
        );
      } else {
        setServerError("Something went wrong. Please try again.");
      }
    },
  });

  const onSubmit = ({ doctor_id, date, time, reason }) => {
    setServerError("");

    const start_time = new Date(`${date}T${time}:00`);
    if (start_time <= new Date()) {
      setServerError("Please pick a future date and time.");
      return;
    }

    mutation.mutate({
      patient_id: patient.id,
      doctor_id: Number(doctor_id),
      start_time: start_time.toISOString(),
      reason,
    });
  };

  if (loadingDoctors) return <p>Loading doctors...</p>;

  return (
    <form onSubmit={handleSubmit(onSubmit)} noValidate>
      <h3>
        Book Appointment for {patient.first_name} {patient.last_name}
      </h3>

      <label htmlFor="doctor_id">Doctor</label>
      <select
        id="doctor_id"
        {...register("doctor_id", { required: "Please select a doctor" })}
      >
        <option value="">Select...</option>
        {doctors?.map((d) => (
          <option key={d.id} value={d.id}>
            Dr. {d.first_name} {d.last_name}
          </option>
        ))}
      </select>
      {errors.doctor_id && (
        <p className="field-error">{errors.doctor_id.message}</p>
      )}

      <label htmlFor="date">Date</label>
      <input
        id="date"
        type="date"
        min={new Date().toISOString().split("T")[0]}
        {...register("date", { required: "Please select a date" })}
      />
      {errors.date && <p className="field-error">{errors.date.message}</p>}

      <label htmlFor="time">Time</label>
      <input
        id="time"
        type="time"
        step="1800"
        {...register("time", { required: "Please select a time" })}
      />
      {errors.time && <p className="field-error">{errors.time.message}</p>}

      <label htmlFor="reason">Reason for visit</label>
      <input
        id="reason"
        {...register("reason", {
          required: "Please enter a reason for the visit",
        })}
      />
      {errors.reason && <p className="field-error">{errors.reason.message}</p>}

      {serverError && <p className="form-error">{serverError}</p>}

      <button type="submit" disabled={isSubmitting || mutation.isPending}>
        {mutation.isPending ? "Booking..." : "Book Appointment"}
      </button>
    </form>
  );
}
