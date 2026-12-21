import { useState } from "react";
import PatientList from "./PatientList";
import RegisterPatientForm from "./RegisterPatientForm";
import BookAppointmentForm from "./BookAppointmentForm";

export default function ReceptionistDashboard() {
  const [view, setView] = useState("list"); // "list" | "register" | "book"
  const [selectedPatient, setSelectedPatient] = useState(null);

  if (view === "register") {
    return <RegisterPatientForm onSuccess={() => setView("list")} />;
  }

  if (view === "book" && selectedPatient) {
    return (
      <BookAppointmentForm
        patient={selectedPatient}
        onSuccess={() => setView("list")}
      />
    );
  }

  return (
    <div>
      <button onClick={() => setView("register")}>Register new patient</button>
      <PatientList
        onBook={(patient) => {
          setSelectedPatient(patient);
          setView("book");
        }}
      />
    </div>
  );
}
