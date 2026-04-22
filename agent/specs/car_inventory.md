Build a Car Inventory Manager in the provided React and TypeScript boilerplate.

The app must use Apollo Client against the mock GraphQL API served by MSW. It
should fetch all cars with the GetCars query and allow a user to add inventory
with the AddCar mutation.

Each car should be shown in a Material UI card with make, model, year, color,
and a responsive image. Use the mobile image at 640px and below, the tablet
image from 641px through 1023px, and the desktop image at 1024px and wider.

The inventory needs a search field that filters by model, a year filter, and
sorting by year or make. Keep GraphQL behavior in a useCars hook and keep
filtering behavior in a reusable useCarFilters hook.

Include unit tests for the main pieces of behavior and validate the result with
type-checking, tests, and a production build.
