import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { fetchEncounter } from "../../api/encounters";
import { updateAppointmentStatus } from "../../api/appointments";
import DiagnosisForm from "./DiagnosisForm";
import PrescriptionForm from "./PrescriptionForm";
import PatientHistory from "./PatientHistory";
import PatientName from "./PatientName";
import { useToast } from "../../components/ToastContext";

export default function EncounterPage() {
  const encounterId = Number(useParams().encounterId);
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [finishError, setFinishError] = useState("");

  const {
    data: encounter,
    isLoading,
    isError,
  } = useQuery({
    queryKey: ["encounter", encounterId],
    queryFn: () => fetchEncounter(encounterId),
  });

  const finish = useMutation({
    mutationFn: () =>
      updateAppointmentStatus(encounter.appointment_id, "completed"),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["appointments"] });
      toast.success("Visit completed");
      navigate("/doctor");
    },
    onError: () =>
      setFinishError(
        "Could not complete the appointment. It may already be completed.",
      ),
  });

  if (isLoading) return <p>Loading consultation...</p>;
  if (isError || !encounter) return <p>Failed to load this consultation.</p>;

  return (
    <div>
      <Link to="/doctor">← Back to today's appointments</Link>
      <h2>Consultation</h2>
      <p>
        Patient: <PatientName id={encounter.patient_id} />
      </p>
      <p>Visit: {new Date(encounter.visit_time).toLocaleString()}</p>
      <p>
        <strong>Chief complaint:</strong> {encounter.chief_complaint}
      </p>
      {encounter.notes && (
        <p>
          <strong>Notes:</strong> {encounter.notes}
        </p>
      )}

      <h3>Diagnoses</h3>
      {encounter.diagnoses.length === 0 ? (
        <p>None recorded yet.</p>
      ) : (
        <ul>
          {encounter.diagnoses.map((d) => (
            <li key={d.id}>
              {d.icd_code ? `[${d.icd_code}] ` : ""}
              {d.description}
            </li>
          ))}
        </ul>
      )}
      <DiagnosisForm encounterId={encounterId} />

      <h3>Prescriptions</h3>
      {encounter.prescriptions.length === 0 ? (
        <p>None recorded yet.</p>
      ) : (
        encounter.prescriptions.map((p) => (
          <div key={p.id}>
            <p>Issued {new Date(p.created_at).toLocaleString()}</p>
            <table>
              <thead>
                <tr>
                  <th>Medicine</th>
                  <th>Dosage</th>
                  <th>Frequency</th>
                  <th>Days</th>
                  <th>Instructions</th>
                </tr>
              </thead>
              <tbody>
                {p.items.map((i) => (
                  <tr key={i.id}>
                    <td>
                      {i.medicine.name} {i.medicine.strength} ({i.medicine.form}
                      )
                    </td>
                    <td>{i.dosage}</td>
                    <td>{i.frequency}</td>
                    <td>{i.duration_days}</td>
                    <td>{i.instructions ?? "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ))
      )}
      <PrescriptionForm encounterId={encounterId} />

      {encounter.appointment_id && (
        <div>
          {finishError && <p className="form-error">{finishError}</p>}
          <button
            onClick={() => {
              setFinishError("");
              finish.mutate();
            }}
            disabled={finish.isPending}
          >
            {finish.isPending ? "Finishing..." : "Finish visit"}
          </button>
        </div>
      )}

      <PatientHistory patientId={encounter.patient_id} />
    </div>
  );
}
