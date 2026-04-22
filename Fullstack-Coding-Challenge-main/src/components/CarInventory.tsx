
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
