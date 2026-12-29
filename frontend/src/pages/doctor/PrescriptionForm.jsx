import { useState } from "react";
import { useForm, useFieldArray } from "react-hook-form";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { addPrescription } from "../../api/encounters";
import { fetchMedicines } from "../../api/medicines";
import { useToast } from "../../components/ToastContext";

const emptyItem = {
  medicine_id: "",
  dosage: "",
  frequency: "",
  duration_days: "",
  instructions: "",
};

export default function PrescriptionForm({ encounterId }) {
  const queryClient = useQueryClient();
  const [serverError, setServerError] = useState("");

  const { data: medicines, isLoading } = useQuery({
    queryKey: ["medicines"],
    queryFn: fetchMedicines,
    staleTime: 10 * 60 * 1000,
  });

  const {
    register,
    control,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm({ defaultValues: { items: [emptyItem] } });
  const { fields, append, remove } = useFieldArray({ control, name: "items" });

  const mutation = useMutation({
    mutationFn: (payload) => addPrescription(encounterId, payload),
    onSuccess: (updatedEncounter) => {
      queryClient.setQueryData(["encounter", encounterId], updatedEncounter);
      toast.success("Prescription saved");
      reset({ items: [emptyItem] });
    },
    onError: (err) => {
      const status = err.response?.status;
      if (status === 403)
        setServerError("Only the treating doctor can change this record.");
      else if (status === 422)
        setServerError(
          "Please check the fields. Duration must be 1 to 365 days.",
        );
      else setServerError("Could not save the prescription. Please try again.");
    },
  });

  const onSubmit = ({ items }) => {
    setServerError("");
    mutation.mutate({
      items: items.map((i) => ({
        medicine_id: Number(i.medicine_id),
        dosage: i.dosage,
        frequency: i.frequency,
        duration_days: Number(i.duration_days),
        instructions: i.instructions || null,
      })),
    });
  };

  if (isLoading) return <p>Loading medicines...</p>;

  return (
    <form onSubmit={handleSubmit(onSubmit)} noValidate>
      <h3>New prescription</h3>

      {fields.map((field, index) => {
        const e = errors.items?.[index];
        return (
          <fieldset key={field.id}>
            <legend>Medicine {index + 1}</legend>

            <label htmlFor={`m-${index}`}>Medicine</label>
            <select
              id={`m-${index}`}
              {...register(`items.${index}.medicine_id`, {
                required: "Select a medicine",
              })}
            >
              <option value="">Select...</option>
              {medicines?.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.name} {m.strength} ({m.form})
                </option>
              ))}
            </select>
            {e?.medicine_id && (
              <p className="field-error">{e.medicine_id.message}</p>
            )}

            <label htmlFor={`d-${index}`}>Dosage</label>
            <input
              id={`d-${index}`}
              placeholder="e.g. 1 tablet"
              {...register(`items.${index}.dosage`, {
                required: "Dosage is required",
              })}
            />
            {e?.dosage && <p className="field-error">{e.dosage.message}</p>}

            <label htmlFor={`f-${index}`}>Frequency</label>
            <input
              id={`f-${index}`}
              placeholder="e.g. twice daily"
              {...register(`items.${index}.frequency`, {
                required: "Frequency is required",
              })}
            />
            {e?.frequency && (
              <p className="field-error">{e.frequency.message}</p>
            )}

            <label htmlFor={`n-${index}`}>Duration (days)</label>
            <input
              id={`n-${index}`}
              type="number"
              {...register(`items.${index}.duration_days`, {
                required: "Duration is required",
                min: { value: 1, message: "Minimum 1 day" },
                max: { value: 365, message: "Maximum 365 days" },
              })}
            />
            {e?.duration_days && (
              <p className="field-error">{e.duration_days.message}</p>
            )}

            <label htmlFor={`i-${index}`}>Instructions (optional)</label>
            <input
              id={`i-${index}`}
              {...register(`items.${index}.instructions`)}
            />

            {fields.length > 1 && (
              <button type="button" onClick={() => remove(index)}>
                Remove
              </button>
            )}
          </fieldset>
        );
      })}

      {fields.length < 20 && (
        <button type="button" onClick={() => append(emptyItem)}>
          + Add another medicine
        </button>
      )}

      {serverError && <p className="form-error">{serverError}</p>}
      <button type="submit" disabled={mutation.isPending}>
        {mutation.isPending ? "Saving..." : "Save prescription"}
      </button>
    </form>
  );
}
