from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class FeaturePlan:
    """Feature switches inferred from the natural-language product spec."""

    car_inventory: bool = True
    graphql_query: bool = True
    graphql_mutation: bool = True
    responsive_images: bool = True
    material_cards: bool = True
    model_search: bool = True
    sorting: bool = True
    year_filter: bool = True
    custom_hooks: bool = True
    unit_tests: bool = True


@dataclass(frozen=True)
class Task:
    """A dependency-aware implementation task."""

    key: str
    title: str
    reason: str
    files: tuple[str, ...] = ()
    dependencies: tuple[str, ...] = ()


@dataclass(frozen=True)
class GeneratedFile:
    path: Path
    purpose: str


@dataclass(frozen=True)
class CommandResult:
    command: tuple[str, ...]
    cwd: Path
    returncode: int
    stdout: str
    stderr: str

    @property
    def ok(self) -> bool:
        return self.returncode == 0

    @property
    def output(self) -> str:
        return "\n".join(part for part in (self.stdout, self.stderr) if part).strip()


@dataclass
class ValidationAttempt:
    index: int
    results: list[CommandResult] = field(default_factory=list)
    remediation_notes: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return bool(self.results) and all(result.ok for result in self.results)


@dataclass
class AgentState:
    spec: str
    target_dir: Path
    features: FeaturePlan
    tasks: list[Task]
    generated_files: list[GeneratedFile] = field(default_factory=list)
    validation_attempts: list[ValidationAttempt] = field(default_factory=list)

    def plan_markdown(self) -> str:
        lines = ["# Agent Plan", ""]
        lines.append("## Inferred Features")
        for name, enabled in self.features.__dict__.items():
            lines.append(f"- {name.replace('_', ' ').title()}: {'yes' if enabled else 'no'}")
        lines.append("")
        lines.append("## Ordered Tasks")
        for index, task in enumerate(self.tasks, start=1):
            deps = ", ".join(task.dependencies) if task.dependencies else "none"
            files = ", ".join(task.files) if task.files else "no direct files"
            lines.append(f"{index}. {task.title}")
            lines.append(f"   - key: `{task.key}`")
            lines.append(f"   - depends on: {deps}")
            lines.append(f"   - writes: {files}")
            lines.append(f"   - why: {task.reason}")
        return "\n".join(lines) + "\n"
