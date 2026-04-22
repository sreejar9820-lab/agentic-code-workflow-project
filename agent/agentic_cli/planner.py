from __future__ import annotations

from .models import FeaturePlan, Task


class Planner:
    """Turns a natural-language spec into ordered implementation tasks."""

    def plan(self, spec: str) -> tuple[FeaturePlan, list[Task]]:
        normalized = " ".join(spec.lower().split())
        is_car_inventory = "car" in normalized and (
            "inventory" in normalized or "vehicle" in normalized
        )

        features = FeaturePlan(
            car_inventory=is_car_inventory or "car" in normalized,
            graphql_query=self._mentions_any(normalized, ("graphql", "apollo", "query", "getcars")),
            graphql_mutation=self._mentions_any(normalized, ("mutation", "add car", "addcar", "form")),
            responsive_images=self._mentions_any(
                normalized, ("responsive", "viewport", "mobile", "tablet", "desktop", "image")
            ),
            material_cards=self._mentions_any(normalized, ("material", "mui", "card")),
            model_search=self._mentions_any(normalized, ("search", "model", "filter")),
            sorting=self._mentions_any(normalized, ("sort", "year", "make")),
            year_filter=self._mentions_any(normalized, ("year filter", "multi-filter", "filter by year")),
            custom_hooks=self._mentions_any(normalized, ("hook", "usecars", "usecarfilters")),
            unit_tests=self._mentions_any(normalized, ("test", "unit", "vitest", "testing library")),
        )

        # The challenge defines these as core requirements, so a terse spec still
        # gets a complete runnable result.
        features = FeaturePlan(
            car_inventory=True,
            graphql_query=True,
            graphql_mutation=True,
            responsive_images=True,
            material_cards=True,
            model_search=True,
            sorting=True,
            year_filter=features.year_filter or True,
            custom_hooks=True,
            unit_tests=True,
        )

        tasks = [
            Task(
                key="inspect-boilerplate",
                title="Confirm the provided React, Apollo, MUI, MSW, and Vitest structure",
                reason="The generator should write into the existing project instead of scaffolding a new stack.",
            ),
            Task(
                key="prepare-target",
                title="Use the existing boilerplate project as the generation target",
                reason="The challenge requires writing into the provided project structure instead of scaffolding.",
                dependencies=("inspect-boilerplate",),
            ),
            Task(
                key="graphql-hook",
                title="Create a useCars hook for GetCars and AddCar",
                reason="GraphQL logic belongs outside presentational components and must share Apollo cache updates.",
                files=("src/hooks/useCars.ts",),
                dependencies=("prepare-target",),
            ),
            Task(
                key="filter-hook",
                title="Create reusable filtering and sorting state",
                reason="Search, year filtering, and sorting are easier to test in a focused hook.",
                files=("src/hooks/useCarFilters.ts",),
                dependencies=("graphql-hook",),
            ),
            Task(
                key="components",
                title="Generate cards, filters, form, and inventory shell",
                reason="The UI should be composed from small components with clear responsibilities.",
                files=(
                    "src/components/CarCard.tsx",
                    "src/components/CarFilters.tsx",
                    "src/components/AddCarForm.tsx",
                    "src/components/CarInventory.tsx",
                    "src/App.tsx",
                ),
                dependencies=("graphql-hook", "filter-hook"),
            ),
            Task(
                key="tests",
                title="Write unit tests for the hook, card, and form",
                reason="Tests give the validation loop fast signals before the app is manually reviewed.",
                files=(
                    "src/__tests__/CarCard.test.tsx",
                    "src/__tests__/AddCarForm.test.tsx",
                    "src/__tests__/useCarFilters.test.tsx",
                ),
                dependencies=("components",),
            ),
            Task(
                key="validate",
                title="Run type-checking, unit tests, and production build",
                reason="The agent should prove the generated output compiles and behaves as expected.",
                dependencies=("tests",),
            ),
        ]
        return features, tasks

    @staticmethod
    def _mentions_any(text: str, terms: tuple[str, ...]) -> bool:
        return any(term in text for term in terms)
