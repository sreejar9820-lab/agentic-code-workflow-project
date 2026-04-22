# Car Inventory Boilerplate

This folder is the React + TypeScript sample project that the agent writes into
or copies from while generating the final application.

## Tech Stack

- React 19 + TypeScript
- Vite
- Apollo Client
- Material UI
- MSW for the mock GraphQL API
- Vitest + Testing Library

## Quick Start

```bash
npm install
npm run dev
npm run test
npm run typecheck
```

## Boilerplate Structure

```text
src/
  main.tsx              # MSW, Apollo, and MUI setup
  App.tsx               # Placeholder app shell
  graphql/              # Apollo client and GraphQL documents
  mocks/                # MSW GraphQL handlers and seed data
  components/           # Example component
  __tests__/            # Example tests
```

The agent code lives outside this folder in `../agent`.
