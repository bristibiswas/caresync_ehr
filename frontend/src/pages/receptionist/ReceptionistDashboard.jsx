import { useState } from "react";
import PatientList from "./PatientList";
import RegisterPatientForm from "./RegisterPatientForm";
import BookAppointmentForm from "./BookAppointmentForm";
import CheckInList from "./CheckInList";

export default function ReceptionistDashboard() {
  const [view, setView] = useState("list"); // "list" | "register" | "book" | "checkin"
  const [selectedPatient, setSelectedPatient] = useState(null);

  if (view === "register") {
    return (
      <div>
        <button onClick={() => setView("list")}>← Back to patient list</button>
        <RegisterPatientForm onSuccess={() => setView("list")} />
      </div>
    );
  }

  if (view === "book" && selectedPatient) {
    return (
      <div>
        <button onClick={() => setView("list")}>← Back to patient list</button>
        <BookAppointmentForm
          patient={selectedPatient}
          onSuccess={() => setView("list")}
        />
      </div>
    );
  }

  if (view === "checkin") {
    return (
      <div>
        <button onClick={() => setView("list")}>← Back to patient list</button>
        <CheckInList />
      </div>
    );
  }

  return (
    <div>
      <button onClick={() => setView("register")}>Register new patient</button>
      <button onClick={() => setView("checkin")}>Check-In</button>
      <PatientList
        onBook={(patient) => {
          setSelectedPatient(patient);
          setView("book");
        }}
      />
    </div>
  );
}
