import { useState } from "react";
import { useForm } from "react-hook-form";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import {
  Link,
  useNavigate,
  useParams,
  useSearchParams,
} from "react-router-dom";
import { startEncounter } from "../../api/encounters";
import PatientName from "./PatientName";
import PatientHistory from "./PatientHistory";
import { useToast } from "../../components/ToastContext";

export default function StartEncounterPage() {
  const { appointmentId } = useParams();
  const [searchParams] = useSearchParams();
  const patientId = Number(searchParams.get("patient"));
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [serverError, setServerError] = useState("");

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm();

  const mutation = useMutation({
    mutationFn: startEncounter,
    onSuccess: (encounter) => {
      queryClient.invalidateQueries({ queryKey: ["history", patientId] });
      navigate(`/doctor/encounters/${encounter.id}`, { replace: true });
    },
    onError: (err) => {
      const status = err.response?.status;
      if (status === 409) {
        setServerError(
          "A consultation already exists for this appointment. Open it from the previous visits below.",
        );
      } else if (status === 403) {
        setServerError(
          "You can only start consultations for your own appointments.",
        );
      } else if (status === 422) {
        setServerError(
          "Please check the fields. The complaint needs at least 3 characters.",
        );
      } else {
        setServerError("Something went wrong. Please try again.");
      }
    },
  });

  if (!patientId)
    return (
      <p className="form-error">Missing patient. Go back to the dashboard.</p>
    );

  const onSubmit = ({ chief_complaint, notes }) => {
    setServerError("");
    mutation.mutate({
      patient_id: patientId,
      appointment_id: Number(appointmentId),
      chief_complaint,
      notes: notes || null,
    });
  };

  return (
    <div>
      <Link to="/doctor">← Back to today's appointments</Link>
      <h2>Start consultation</h2>
      <p>
        Patient: <PatientName id={patientId} />
      </p>

      <form onSubmit={handleSubmit(onSubmit)} noValidate>
        <label htmlFor="chief_complaint">Chief complaint</label>
        <input
          id="chief_complaint"
          {...register("chief_complaint", {
            required: "Chief complaint is required",
            minLength: { value: 3, message: "At least 3 characters" },
          })}
        />
        {errors.chief_complaint && (
          <p className="field-error">{errors.chief_complaint.message}</p>
        )}

        <label htmlFor="notes">Notes (optional)</label>
        <textarea id="notes" rows={4} {...register("notes")} />

        {serverError && <p className="form-error">{serverError}</p>}

        <button type="submit" disabled={mutation.isPending}>
          {mutation.isPending ? "Starting..." : "Start consultation"}
        </button>
      </form>

      <PatientHistory patientId={patientId} />
    </div>
  );
}
