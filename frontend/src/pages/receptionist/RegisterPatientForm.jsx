import { useForm } from "react-hook-form";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { createPatient } from "../../api/patients";
import { useToast } from "../../components/ToastContext";

export default function RegisterPatientForm({ onSuccess }) {
  const queryClient = useQueryClient();
  const [serverError, setServerError] = useState("");
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm();

  const mutation = useMutation({
    mutationFn: createPatient,
    onSuccess: (newPatient) => {
      queryClient.invalidateQueries({ queryKey: ["patients"] });
      toast.success("Patient registered");
      reset();
      onSuccess?.(newPatient);
    },
    onError: (err) => {
      if (err.response?.status === 422) {
        setServerError("Please check the fields — some values are invalid.");
      } else {
        setServerError("Something went wrong. Please try again.");
      }
    },
  });

  const onSubmit = (formData) => {
    setServerError("");
    mutation.mutate(formData);
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} noValidate>
      <h3>Register Patient</h3>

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

      <label htmlFor="date_of_birth">Date of birth</label>
      <input
        id="date_of_birth"
        type="date"
        {...register("date_of_birth", {
          required: "Date of birth is required",
        })}
      />
      {errors.date_of_birth && (
        <p className="field-error">{errors.date_of_birth.message}</p>
      )}

      <label htmlFor="gender">Gender</label>
      <select
        id="gender"
        {...register("gender", { required: "Gender is required" })}
      >
        <option value="">Select...</option>
        <option value="male">Male</option>
        <option value="female">Female</option>
        <option value="other">Other</option>
      </select>
      {errors.gender && <p className="field-error">{errors.gender.message}</p>}

      <label htmlFor="phone">Phone</label>
      <input
        id="phone"
        {...register("phone", { required: "Phone is required" })}
      />
      {errors.phone && <p className="field-error">{errors.phone.message}</p>}

      <label htmlFor="email">Email</label>
      <input
        id="email"
        type="email"
        {...register("email", { required: "Email is required" })}
      />
      {errors.email && <p className="field-error">{errors.email.message}</p>}

      <label htmlFor="address">Address</label>
      <input
        id="address"
        {...register("address", { required: "Address is required" })}
      />
      {errors.address && (
        <p className="field-error">{errors.address.message}</p>
      )}

      {serverError && <p className="form-error">{serverError}</p>}

      <button type="submit" disabled={isSubmitting || mutation.isPending}>
        {mutation.isPending ? "Registering..." : "Register Patient"}
      </button>
    </form>
  );
}
