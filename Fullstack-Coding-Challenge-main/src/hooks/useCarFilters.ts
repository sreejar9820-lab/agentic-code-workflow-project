
import { useMemo, useState } from "react";
import type { Car } from "@/types";

export type SortKey = "year" | "make";
export type SortDirection = "asc" | "desc";

export function useCarFilters(cars: Car[]) {
  const [modelSearch, setModelSearch] = useState("");
  const [yearFilter, setYearFilter] = useState("all");
  const [sortKey, setSortKey] = useState<SortKey>("year");
  const [sortDirection, setSortDirection] = useState<SortDirection>("desc");

  const years = useMemo(
    () => Array.from(new Set(cars.map((car) => car.year))).sort((a, b) => b - a),
    [cars]
  );

  const filteredCars = useMemo(() => {
    const normalizedSearch = modelSearch.trim().toLowerCase();
    const selectedYear = yearFilter === "all" ? null : Number(yearFilter);

    const matchingCars = cars.filter((car) => {
      const matchesModel =
        normalizedSearch.length === 0 ||
        car.model.toLowerCase().includes(normalizedSearch);
      const matchesYear = selectedYear === null || car.year === selectedYear;

      return matchesModel && matchesYear;
    });

    return [...matchingCars].sort((first, second) => {
      const comparison =
        sortKey === "make"
          ? first.make.localeCompare(second.make)
          : first.year - second.year;

      return sortDirection === "asc" ? comparison : -comparison;
    });
  }, [cars, modelSearch, sortDirection, sortKey, yearFilter]);

  return {
    filteredCars,
    modelSearch,
    setModelSearch,
    yearFilter,
    setYearFilter,
    years,
    sortKey,
    setSortKey,
    sortDirection,
    setSortDirection,
  };
}
