import { useState } from "react";
import PatientList from "./PatientList";
import RegisterPatientForm from "./RegisterPatientForm";

export default function ReceptionistDashboard() {
  const [showForm, setShowForm] = useState(false);

  return (
    <div>
      <button onClick={() => setShowForm((v) => !v)}>
        {showForm ? "Back to patient list" : "Register new patient"}
      </button>

      {showForm ? (
        <RegisterPatientForm onSuccess={() => setShowForm(false)} />
      ) : (
        <PatientList />
      )}
    </div>
  );
}