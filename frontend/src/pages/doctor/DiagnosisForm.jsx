import { useState } from "react";
import { useForm } from "react-hook-form";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { addDiagnosis } from "../../api/encounters";
import { useToast } from "../../components/ToastContext";

export default function DiagnosisForm({ encounterId }) {
  const queryClient = useQueryClient();
  const [serverError, setServerError] = useState("");
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm();

  const mutation = useMutation({
    mutationFn: (payload) => addDiagnosis(encounterId, payload),
    onSuccess: (updatedEncounter) => {
      queryClient.setQueryData(["encounter", encounterId], updatedEncounter);
      toast.success("Diagnosis added");
      reset();
    },
    onError: (err) => {
      setServerError(
        err.response?.status === 403
          ? "Only the treating doctor can change this record."
          : "Could not add the diagnosis. Please try again.",
      );
    },
  });

  const onSubmit = ({ icd_code, description }) => {
    setServerError("");
    mutation.mutate({ icd_code: icd_code || null, description });
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} noValidate>
      <h3>Add diagnosis</h3>

      <label htmlFor="icd_code">ICD code (optional)</label>
      <input id="icd_code" {...register("icd_code")} />

      <label htmlFor="description">Description</label>
      <input
        id="description"
        {...register("description", {
          required: "Description is required",
          minLength: { value: 2, message: "At least 2 characters" },
        })}
      />
      {errors.description && (
        <p className="field-error">{errors.description.message}</p>
      )}

      {serverError && <p className="form-error">{serverError}</p>}
      <button type="submit" disabled={mutation.isPending}>
        {mutation.isPending ? "Adding..." : "Add diagnosis"}
      </button>
    </form>
  );
}
