
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { CarCard } from "@/components/CarCard";
import type { Car } from "@/types";

const car: Car = {
  id: "7",
  make: "Toyota",
  model: "Supra",
  year: 2025,
  color: "Yellow",
  mobile: "https://example.com/supra-mobile.jpg",
  tablet: "https://example.com/supra-tablet.jpg",
  desktop: "https://example.com/supra-desktop.jpg",
};

describe("CarCard", () => {
  it("renders the car details and responsive image sources", () => {
    const { container } = render(<CarCard car={car} />);

    expect(screen.getByRole("heading", { name: "2025 Toyota Supra" })).toBeInTheDocument();
    expect(screen.getByText("Yellow")).toBeInTheDocument();
    expect(screen.getByRole("img", { name: /toyota supra in yellow/i })).toHaveAttribute(
      "src",
      car.mobile
    );
    expect(container.querySelector('source[media="(min-width: 1024px)"]')).toHaveAttribute(
      "srcset",
      car.desktop
    );
    expect(container.querySelector('source[media="(min-width: 641px)"]')).toHaveAttribute(
      "srcset",
      car.tablet
    );
  });
});
