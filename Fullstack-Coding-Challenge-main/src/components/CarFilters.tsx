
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
