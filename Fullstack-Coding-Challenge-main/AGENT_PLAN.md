# Agent Plan

## Inferred Features
- Car Inventory: yes
- Graphql Query: yes
- Graphql Mutation: yes
- Responsive Images: yes
- Material Cards: yes
- Model Search: yes
- Sorting: yes
- Year Filter: yes
- Custom Hooks: yes
- Unit Tests: yes

## Ordered Tasks
1. Confirm the provided React, Apollo, MUI, MSW, and Vitest structure
   - key: `inspect-boilerplate`
   - depends on: none
   - writes: no direct files
   - why: The generator should write into the existing project instead of scaffolding a new stack.
2. Use the existing boilerplate project as the generation target
   - key: `prepare-target`
   - depends on: inspect-boilerplate
   - writes: no direct files
   - why: The challenge requires writing into the provided project structure instead of scaffolding.
3. Create a useCars hook for GetCars and AddCar
   - key: `graphql-hook`
   - depends on: prepare-target
   - writes: src/hooks/useCars.ts
   - why: GraphQL logic belongs outside presentational components and must share Apollo cache updates.
4. Create reusable filtering and sorting state
   - key: `filter-hook`
   - depends on: graphql-hook
   - writes: src/hooks/useCarFilters.ts
   - why: Search, year filtering, and sorting are easier to test in a focused hook.
5. Generate cards, filters, form, and inventory shell
   - key: `components`
   - depends on: graphql-hook, filter-hook
   - writes: src/components/CarCard.tsx, src/components/CarFilters.tsx, src/components/AddCarForm.tsx, src/components/CarInventory.tsx, src/App.tsx
   - why: The UI should be composed from small components with clear responsibilities.
6. Write unit tests for the hook, card, and form
   - key: `tests`
   - depends on: components
   - writes: src/__tests__/CarCard.test.tsx, src/__tests__/AddCarForm.test.tsx, src/__tests__/useCarFilters.test.tsx
   - why: Tests give the validation loop fast signals before the app is manually reviewed.
7. Run type-checking, unit tests, and production build
   - key: `validate`
   - depends on: tests
   - writes: no direct files
   - why: The agent should prove the generated output compiles and behaves as expected.
