
import { useState } from "react";
import type { ChangeEvent, FormEvent } from "react";
import { Alert, Box, Button, Stack, TextField, Typography } from "@mui/material";
import type { AddCarInput } from "@/hooks/useCars";

interface AddCarFormProps {
  onAddCar: (input: AddCarInput) => Promise<void>;
  isSubmitting?: boolean;
  errorMessage?: string;
}

interface FormState {
  make: string;
  model: string;
  year: string;
  color: string;
}

const initialForm: FormState = {
  make: "",
  model: "",
  year: "",
  color: "",
};

export function AddCarForm({
  onAddCar,
  isSubmitting = false,
  errorMessage,
}: AddCarFormProps) {
  const [form, setForm] = useState<FormState>(initialForm);
  const [localError, setLocalError] = useState("");

  const handleChange =
    (field: keyof FormState) => (event: ChangeEvent<HTMLInputElement>) => {
      setForm((current) => ({ ...current, [field]: event.target.value }));
    };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setLocalError("");

    const year = Number(form.year);
    if (!form.make.trim() || !form.model.trim() || !form.color.trim()) {
      setLocalError("Make, model, and color are required.");
      return;
    }

    if (!Number.isInteger(year) || year < 1886 || year > new Date().getFullYear() + 1) {
      setLocalError("Enter a realistic four-digit year.");
      return;
    }

    await onAddCar({
      make: form.make.trim(),
      model: form.model.trim(),
      year,
      color: form.color.trim(),
    });
    setForm(initialForm);
  };

  return (
    <Box
      component="form"
      onSubmit={handleSubmit}
      sx={{
        border: "1px solid",
        borderColor: "divider",
        borderRadius: 2,
        p: { xs: 2, md: 3 },
      }}
    >
      <Stack spacing={2}>
        <Typography variant="h5" component="h2">
          Add Car
        </Typography>
        {(localError || errorMessage) && (
          <Alert severity="error">{localError || errorMessage}</Alert>
        )}
        <Stack direction={{ xs: "column", md: "row" }} spacing={2}>
          <TextField
            required
            fullWidth
            label="Make"
            value={form.make}
            onChange={handleChange("make")}
          />
          <TextField
            required
            fullWidth
            label="Model"
            value={form.model}
            onChange={handleChange("model")}
          />
        </Stack>
        <Stack direction={{ xs: "column", md: "row" }} spacing={2}>
          <TextField
            required
            fullWidth
            label="Year"
            type="number"
            value={form.year}
            onChange={handleChange("year")}
            inputProps={{ min: 1886, max: new Date().getFullYear() + 1 }}
          />
          <TextField
            required
            fullWidth
            label="Color"
            value={form.color}
            onChange={handleChange("color")}
          />
        </Stack>
        <Box>
          <Button type="submit" variant="contained" disabled={isSubmitting}>
            {isSubmitting ? "Adding..." : "Add Car"}
          </Button>
        </Box>
      </Stack>
    </Box>
  );
}
