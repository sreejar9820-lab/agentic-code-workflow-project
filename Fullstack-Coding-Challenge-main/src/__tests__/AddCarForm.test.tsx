
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { AddCarForm } from "@/components/AddCarForm";

describe("AddCarForm", () => {
  it("submits trimmed car details", async () => {
    const user = userEvent.setup();
    const onAddCar = vi.fn().mockResolvedValue(undefined);

    render(<AddCarForm onAddCar={onAddCar} />);

    await user.type(screen.getByLabelText(/make/i), " Nissan ");
    await user.type(screen.getByLabelText(/model/i), " Z ");
    await user.type(screen.getByLabelText(/year/i), "2024");
    await user.type(screen.getByLabelText(/color/i), " Blue ");
    await user.click(screen.getByRole("button", { name: /add car/i }));

    expect(onAddCar).toHaveBeenCalledWith({
      make: "Nissan",
      model: "Z",
      year: 2024,
      color: "Blue",
    });
  });

  it("shows a validation message for unrealistic years", async () => {
    const user = userEvent.setup();
    const onAddCar = vi.fn().mockResolvedValue(undefined);

    render(<AddCarForm onAddCar={onAddCar} />);

    await user.type(screen.getByLabelText(/make/i), "Ford");
    await user.type(screen.getByLabelText(/model/i), "Focus");
    await user.type(screen.getByLabelText(/year/i), "1800");
    await user.type(screen.getByLabelText(/color/i), "Red");
    await user.click(screen.getByRole("button", { name: /add car/i }));

    expect(await screen.findByText(/realistic four-digit year/i)).toBeInTheDocument();
    expect(onAddCar).not.toHaveBeenCalled();
  });
});
