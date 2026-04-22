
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
