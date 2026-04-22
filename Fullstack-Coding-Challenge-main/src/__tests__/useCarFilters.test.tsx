
import { act, renderHook } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { useCarFilters } from "@/hooks/useCarFilters";
import type { Car } from "@/types";

const cars: Car[] = [
  {
    id: "1",
    make: "Toyota",
    model: "Camry",
    year: 2024,
    color: "Silver",
    mobile: "",
    tablet: "",
    desktop: "",
  },
  {
    id: "2",
    make: "Honda",
    model: "Civic",
    year: 2023,
    color: "Blue",
    mobile: "",
    tablet: "",
    desktop: "",
  },
  {
    id: "3",
    make: "Tesla",
    model: "Model 3",
    year: 2024,
    color: "White",
    mobile: "",
    tablet: "",
    desktop: "",
  },
];

describe("useCarFilters", () => {
  it("filters by model text", () => {
    const { result } = renderHook(() => useCarFilters(cars));

    act(() => result.current.setModelSearch("civ"));

    expect(result.current.filteredCars.map((car) => car.model)).toEqual(["Civic"]);
  });

  it("filters by year and sorts by make", () => {
    const { result } = renderHook(() => useCarFilters(cars));

    act(() => {
      result.current.setYearFilter("2024");
      result.current.setSortKey("make");
      result.current.setSortDirection("asc");
    });

    expect(result.current.filteredCars.map((car) => car.make)).toEqual(["Tesla", "Toyota"]);
  });
});
