# Agentic Car Inventory Generator

This folder contains a Python CLI that reads a natural-language product
specification and generates a React + TypeScript Car Inventory Manager from
the sibling Vite boilerplate in `../Fullstack-Coding-Challenge-main`. It writes
into that existing project structure in place; it does not scaffold or copy a
new app directory.

The default agent is deterministic so it can run in an offline review
environment. It still follows an agentic loop: plan the work, call file-system
tools to write each file, run shell validation tools, inspect failures, and
retry once with targeted remediation.

## Quick Start

```bash
cd agent
python3 agent_cli.py --spec-file specs/car_inventory.md
cd ../Fullstack-Coding-Challenge-main
npm install
npm run dev
```

Useful flags:

- `--print-plan` prints the ordered implementation plan.
- `--target ../Fullstack-Coding-Challenge-main` points at the boilerplate. This
  is the default when running from this folder.
- `--max-retries 1` controls the validation repair loop.
- `--no-validate` writes the app without running npm commands.
- `--skip-install` skips `npm install` when dependencies are already present.

## Folder Layout

```text
Project/
  agent/                         # Python agent, docs, and specs
  Fullstack-Coding-Challenge-main/ # Boilerplate target used for generation
```

## Generated App

The generated app implements:

- Apollo `GetCars` query and `AddCar` mutation through `src/hooks/useCars.ts`
- Responsive mobile, tablet, and desktop car images
- Material UI car cards
- Add Car form with client-side validation
- Model search, year filtering, and make/year sorting
- `useCarFilters()` for reusable filter state
- Unit tests for the card, form, and filtering hook

After a successful run, the target boilerplate includes:

- `AGENT_PLAN.md` with inferred features and ordered tasks
- `SPEC.md` with the consumed natural-language input
- `VALIDATION.md` with typecheck, test, build, and retry logs

## Architecture

The full architecture and flow diagram is available as an SVG:

![Agentic CLI flow and generated app architecture](docs/architecture-flow.svg)

```mermaid
flowchart TD
  A["Spec input"] --> B["Planner"]
  B --> C["Task list and feature plan"]
  C --> D["FileTool inspects target boilerplate"]
  D --> E["Generator writes React files"]
  E --> F["ShellTool runs npm install, typecheck, test, build"]
  F --> G{"Validation passed?"}
  G -- "yes" --> H["Runnable boilerplate app"]
  G -- "no" --> I["Remediator reads errors"]
  I --> E
```

### Design Decisions

- **Plain Python over a framework:** the loop is small enough that explicit
  functions are easier to audit than a heavier agent framework.
- **Deterministic generation:** reviewers can run the CLI without model access
  or network LLM calls. This also keeps cost at `$0` per run.
- **Tool boundaries:** file writes and shell commands are isolated in
  `agentic_cli/tools.py`, which makes the workflow visible and testable.
- **Focused retry loop:** validation failures are captured in `VALIDATION.md`;
  known missing-module and matcher setup failures trigger a rewrite or setup
  fix before retrying.

## LLM Provider

No hosted LLM is required by default. The CLI is structured so an OpenAI,
Anthropic, or local provider can be added later at the planner or generator
boundary, but the submitted workflow avoids API cost and flaky network access.

Approximate cost per run: `0` hosted tokens and `$0` API cost.

## What I Would Improve

- Add provider adapters that can propose alternate component plans for modified
  specs while keeping the deterministic generator as a fallback.
- Add Playwright smoke tests for the responsive image behavior in real
  viewports.
- Store validation summaries as JSON as well as Markdown for easier automation.
