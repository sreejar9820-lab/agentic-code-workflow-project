from __future__ import annotations

from textwrap import dedent

from .models import FeaturePlan


class ReactAppGenerator:
    """Generates the React files for the planned car inventory application."""

    def build_files(self, _features: FeaturePlan) -> dict[str, tuple[str, str]]:
        return {
            "src/hooks/useCars.ts": (self._use_cars(), "Apollo query/mutation hook"),
            "src/hooks/useCarFilters.ts": (self._use_car_filters(), "Search, filter, and sort hook"),
            "src/components/CarCard.tsx": (self._car_card(), "Responsive MUI car card"),
            "src/components/CarFilters.tsx": (self._car_filters(), "Controlled search and sorting controls"),
            "src/components/AddCarForm.tsx": (self._add_car_form(), "GraphQL-backed add form"),
            "src/components/CarInventory.tsx": (self._car_inventory(), "Page composition"),
            "src/App.tsx": (self._app(), "Application entry component"),
            "src/__tests__/CarCard.test.tsx": (self._car_card_test(), "Card rendering tests"),
            "src/__tests__/AddCarForm.test.tsx": (self._add_car_form_test(), "Form submission tests"),
            "src/__tests__/useCarFilters.test.tsx": (
                self._use_car_filters_test(),
                "Filter hook behavior tests",
            ),
        }

    def _use_cars(self) -> str:
        return dedent(
            """
            import { useMutation, useQuery } from "@apollo/client";
            import { ADD_CAR, GET_CARS } from "@/graphql/queries";
            import type { Car } from "@/types";

            export interface AddCarInput {
              make: string;
              model: string;
              year: number;
              color: string;
            }

            interface CarsQueryData {
              cars: Car[];
            }

            interface AddCarMutationData {
              addCar: Car;
            }

            export function useCars() {
              const { data, loading, error } = useQuery<CarsQueryData>(GET_CARS);
              const [addCarMutation, { loading: adding, error: addError }] =
                useMutation<AddCarMutationData, AddCarInput>(ADD_CAR, {
                  update(cache, result) {
                    const addedCar = result.data?.addCar;
                    if (!addedCar) {
                      return;
                    }

                    const existing = cache.readQuery<CarsQueryData>({ query: GET_CARS });
                    if (!existing) {
                      return;
                    }

                    cache.writeQuery<CarsQueryData>({
                      query: GET_CARS,
                      data: { cars: [...existing.cars, addedCar] },
                    });
                  },
                });

              async function addCar(input: AddCarInput) {
                await addCarMutation({ variables: input });
              }

              return {
                cars: data?.cars ?? [],
                loading,
                error,
                addCar,
                adding,
                addError,
              };
            }
            """
        )

    def _use_car_filters(self) -> str:
        return dedent(
            """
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
            """
        )

    def _car_card(self) -> str:
        return dedent(
            """
            import { Box, Card, CardContent, Chip, Stack, Typography } from "@mui/material";
            import type { Car } from "@/types";

            interface CarCardProps {
              car: Car;
            }

            export function CarCard({ car }: CarCardProps) {
              const title = `${car.year} ${car.make} ${car.model}`;

              return (
                <Card
                  variant="outlined"
                  sx={{
                    borderRadius: 2,
                    height: "100%",
                    overflow: "hidden",
                  }}
                >
                  <Box component="picture">
                    <source media="(min-width: 1024px)" srcSet={car.desktop} />
                    <source media="(min-width: 641px)" srcSet={car.tablet} />
                    <Box
                      component="img"
                      src={car.mobile}
                      alt={`${title} in ${car.color}`}
                      sx={{
                        aspectRatio: "16 / 9",
                        display: "block",
                        objectFit: "cover",
                        width: "100%",
                      }}
                    />
                  </Box>
                  <CardContent>
                    <Stack spacing={1.25}>
                      <Typography variant="h6" component="h2">
                        {title}
                      </Typography>
                      <Stack direction="row" spacing={1} useFlexGap flexWrap="wrap">
                        <Chip label={car.color} size="small" />
                        <Chip label={`ID ${car.id}`} size="small" variant="outlined" />
                      </Stack>
                    </Stack>
                  </CardContent>
                </Card>
              );
            }
            """
        )

    def _car_filters(self) -> str:
        return dedent(
            """
            import {
              Box,
              FormControl,
              InputLabel,
              MenuItem,
              Select,
              Stack,
              TextField,
            } from "@mui/material";
            import type { SelectChangeEvent } from "@mui/material/Select";
            import type { SortDirection, SortKey } from "@/hooks/useCarFilters";

            interface CarFiltersProps {
              modelSearch: string;
              onModelSearchChange: (value: string) => void;
              yearFilter: string;
              onYearFilterChange: (value: string) => void;
              years: number[];
              sortKey: SortKey;
              onSortKeyChange: (value: SortKey) => void;
              sortDirection: SortDirection;
              onSortDirectionChange: (value: SortDirection) => void;
            }

            export function CarFilters({
              modelSearch,
              onModelSearchChange,
              yearFilter,
              onYearFilterChange,
              years,
              sortKey,
              onSortKeyChange,
              sortDirection,
              onSortDirectionChange,
            }: CarFiltersProps) {
              const handleYearChange = (event: SelectChangeEvent) => {
                onYearFilterChange(event.target.value);
              };

              const handleSortKeyChange = (event: SelectChangeEvent) => {
                onSortKeyChange(event.target.value as SortKey);
              };

              const handleSortDirectionChange = (event: SelectChangeEvent) => {
                onSortDirectionChange(event.target.value as SortDirection);
              };

              return (
                <Box aria-label="Inventory filters">
                  <Stack direction={{ xs: "column", md: "row" }} spacing={2}>
                    <TextField
                      fullWidth
                      label="Search by model"
                      value={modelSearch}
                      onChange={(event) => onModelSearchChange(event.target.value)}
                    />
                    <FormControl fullWidth>
                      <InputLabel id="year-filter-label">Year</InputLabel>
                      <Select
                        labelId="year-filter-label"
                        label="Year"
                        value={yearFilter}
                        onChange={handleYearChange}
                      >
                        <MenuItem value="all">All years</MenuItem>
                        {years.map((year) => (
                          <MenuItem key={year} value={String(year)}>
                            {year}
                          </MenuItem>
                        ))}
                      </Select>
                    </FormControl>
                    <FormControl fullWidth>
                      <InputLabel id="sort-key-label">Sort by</InputLabel>
                      <Select
                        labelId="sort-key-label"
                        label="Sort by"
                        value={sortKey}
                        onChange={handleSortKeyChange}
                      >
                        <MenuItem value="year">Year</MenuItem>
                        <MenuItem value="make">Make</MenuItem>
                      </Select>
                    </FormControl>
                    <FormControl fullWidth>
                      <InputLabel id="sort-direction-label">Direction</InputLabel>
                      <Select
                        labelId="sort-direction-label"
                        label="Direction"
                        value={sortDirection}
                        onChange={handleSortDirectionChange}
                      >
                        <MenuItem value="asc">Ascending</MenuItem>
                        <MenuItem value="desc">Descending</MenuItem>
                      </Select>
                    </FormControl>
                  </Stack>
                </Box>
              );
            }
            """
        )

    def _add_car_form(self) -> str:
        return dedent(
            """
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
            """
        )

    def _car_inventory(self) -> str:
        return dedent(
            """
            import { Alert, Box, CircularProgress, Container, Stack, Typography } from "@mui/material";
            import { AddCarForm } from "@/components/AddCarForm";
            import { CarCard } from "@/components/CarCard";
            import { CarFilters } from "@/components/CarFilters";
            import { useCarFilters } from "@/hooks/useCarFilters";
            import { useCars } from "@/hooks/useCars";

            export function CarInventory() {
              const { cars, loading, error, addCar, adding, addError } = useCars();
              const filters = useCarFilters(cars);

              if (loading) {
                return (
                  <Container maxWidth="lg" sx={{ py: 4 }}>
                    <CircularProgress aria-label="Loading cars" />
                  </Container>
                );
              }

              if (error) {
                return (
                  <Container maxWidth="lg" sx={{ py: 4 }}>
                    <Alert severity="error">{error.message}</Alert>
                  </Container>
                );
              }

              return (
                <Container maxWidth="lg" sx={{ py: 4 }}>
                  <Stack spacing={4}>
                    <Box>
                      <Typography variant="h3" component="h1" gutterBottom>
                        Car Inventory Manager
                      </Typography>
                      <Typography color="text.secondary">
                        Track available cars, add new inventory, and narrow the list by model,
                        year, make, or color.
                      </Typography>
                    </Box>

                    <AddCarForm
                      onAddCar={addCar}
                      isSubmitting={adding}
                      errorMessage={addError?.message}
                    />

                    <CarFilters
                      modelSearch={filters.modelSearch}
                      onModelSearchChange={filters.setModelSearch}
                      yearFilter={filters.yearFilter}
                      onYearFilterChange={filters.setYearFilter}
                      years={filters.years}
                      sortKey={filters.sortKey}
                      onSortKeyChange={filters.setSortKey}
                      sortDirection={filters.sortDirection}
                      onSortDirectionChange={filters.setSortDirection}
                    />

                    <Stack spacing={2}>
                      <Typography variant="h5" component="h2">
                        {filters.filteredCars.length} car
                        {filters.filteredCars.length === 1 ? "" : "s"} found
                      </Typography>
                      {filters.filteredCars.length === 0 ? (
                        <Alert severity="info">No cars match the current filters.</Alert>
                      ) : (
                        <Box
                          sx={{
                            display: "grid",
                            gap: 3,
                            gridTemplateColumns: {
                              xs: "1fr",
                              md: "repeat(2, minmax(0, 1fr))",
                              lg: "repeat(3, minmax(0, 1fr))",
                            },
                          }}
                        >
                          {filters.filteredCars.map((car) => (
                            <CarCard key={car.id} car={car} />
                          ))}
                        </Box>
                      )}
                    </Stack>
                  </Stack>
                </Container>
              );
            }
            """
        )

    def _app(self) -> str:
        return dedent(
            """
            import { CarInventory } from "@/components/CarInventory";

            export default function App() {
              return <CarInventory />;
            }
            """
        )

    def _car_card_test(self) -> str:
        return dedent(
            """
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
            """
        )

    def _add_car_form_test(self) -> str:
        return dedent(
            """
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
            """
        )

    def _use_car_filters_test(self) -> str:
        return dedent(
            """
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
            """
        )
