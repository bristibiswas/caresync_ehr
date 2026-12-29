import { useState } from "react";
import { useForm } from "react-hook-form";
import {
  useMutation,
  useQuery,
  useQueryClient,
  keepPreviousData,
} from "@tanstack/react-query";
import { createDoctor, fetchDoctorsPage } from "../../api/doctors";
import Pagination from "../../components/Pagination";
import { useToast } from "../../components/ToastContext";

const PAGE_SIZE = 20;

function CreateDoctorForm({ onDone }) {
  const queryClient = useQueryClient();
  const [serverError, setServerError] = useState("");
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm();

  const mutation = useMutation({
    mutationFn: createDoctor,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["doctors"] });
      toast.success("Doctor created");
      onDone();
    },
    onError: (err) => {
      const status = err.response?.status;
      const detail = err.response?.data?.detail;
      if (status === 409) {
        setServerError(
          typeof detail === "string"
            ? detail
            : "Email or license number already exists.",
        );
      } else if (status === 422) {
        setServerError(
          "Please check the fields. Use a normal email domain such as @example.com.",
        );
      } else {
        setServerError("Something went wrong. Please try again.");
      }
    },
  });

  const onSubmit = (values) => {
    setServerError("");
    mutation.mutate(values);
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} noValidate>
      <h3>Create doctor</h3>

      <label htmlFor="email">Login email</label>
      <input
        id="email"
        type="email"
        {...register("email", { required: "Email is required" })}
      />
      {errors.email && <p className="field-error">{errors.email.message}</p>}

      <label htmlFor="password">Temporary password</label>
      <input
        id="password"
        type="password"
        {...register("password", {
          required: "Password is required",
          minLength: { value: 8, message: "At least 8 characters" },
        })}
      />
      {errors.password && (
        <p className="field-error">{errors.password.message}</p>
      )}

      <label htmlFor="first_name">First name</label>
      <input
        id="first_name"
        {...register("first_name", { required: "First name is required" })}
      />
      {errors.first_name && (
        <p className="field-error">{errors.first_name.message}</p>
      )}

      <label htmlFor="last_name">Last name</label>
      <input
        id="last_name"
        {...register("last_name", { required: "Last name is required" })}
      />
      {errors.last_name && (
        <p className="field-error">{errors.last_name.message}</p>
      )}

      <label htmlFor="specialization">Specialization</label>
      <input
        id="specialization"
        {...register("specialization", {
          required: "Specialization is required",
        })}
      />
      {errors.specialization && (
        <p className="field-error">{errors.specialization.message}</p>
      )}

      <label htmlFor="license_number">License number</label>
      <input
        id="license_number"
        {...register("license_number", {
          required: "License number is required",
          minLength: { value: 3, message: "At least 3 characters" },
        })}
      />
      {errors.license_number && (
        <p className="field-error">{errors.license_number.message}</p>
      )}

      {serverError && <p className="form-error">{serverError}</p>}

      <button type="submit" disabled={mutation.isPending}>
        {mutation.isPending ? "Creating..." : "Create doctor"}
      </button>
      <button type="button" onClick={onDone}>
        Cancel
      </button>
    </form>
  );
}

export default function DoctorsPage() {
  const [page, setPage] = useState(1);
  const [creating, setCreating] = useState(false);

  const { data, isLoading, isError } = useQuery({
    queryKey: ["doctors", "page", page],
    queryFn: () => fetchDoctorsPage({ page, pageSize: PAGE_SIZE }),
    placeholderData: keepPreviousData,
  });

  if (creating) return <CreateDoctorForm onDone={() => setCreating(false)} />;
  if (isLoading) return <p>Loading doctors...</p>;
  if (isError) return <p>Failed to load doctors.</p>;

  const doctors = data?.items ?? [];

  return (
    <div>
      <h2>Doctors</h2>
      <button onClick={() => setCreating(true)}>Create doctor</button>

      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Specialization</th>
            <th>License</th>
          </tr>
        </thead>
        <tbody>
          {doctors.map((d) => (
            <tr key={d.id}>
              <td>{d.id}</td>
              <td>
                Dr. {d.first_name} {d.last_name}
              </td>
              <td>{d.specialization}</td>
              <td>{d.license_number}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {doctors.length === 0 && <p>No doctors yet.</p>}

      <Pagination
        page={page}
        total={data?.total}
        pageSize={PAGE_SIZE}
        onChange={setPage}
      />
    </div>
  );
}
