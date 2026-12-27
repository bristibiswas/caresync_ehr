import { useQuery } from "@tanstack/react-query";
import { fetchPatient } from "../../api/patients";

export default function PatientName({ id }) {
  const { data } = useQuery({
    queryKey: ["patient", id],
    queryFn: () => fetchPatient(id),
    staleTime: 5 * 60 * 1000,
  });
  return (
    <>
      {data
        ? `${data.first_name} ${data.last_name} (${data.mrn})`
        : `Patient #${id}`}
    </>
  );
}
