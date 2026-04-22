from __future__ import annotations

from pathlib import Path

from .generator import ReactAppGenerator
from .models import AgentState, CommandResult, ValidationAttempt
from .tools import FileTool, ShellTool


class Validator:
    """Runs validation and feeds failures into a small remediation loop."""

    def __init__(
        self,
        *,
        shell: ShellTool,
        file_tool: FileTool,
        generator: ReactAppGenerator,
        install: bool,
    ) -> None:
        self.shell = shell
        self.file_tool = file_tool
        self.generator = generator
        self.install = install

    def validate(self, state: AgentState, *, max_retries: int) -> bool:
        for attempt_index in range(1, max_retries + 2):
            attempt = ValidationAttempt(index=attempt_index)
            state.validation_attempts.append(attempt)

            for command in self._commands(state.target_dir):
                result = self.shell.run(command, state.target_dir, timeout_seconds=240)
                attempt.results.append(result)
                if not result.ok:
                    break

            if attempt.ok:
                return True

            if attempt_index <= max_retries:
                attempt.remediation_notes.extend(self._remediate(state, attempt))

        return False

    def _commands(self, target_dir: Path) -> list[tuple[str, ...]]:
        commands: list[tuple[str, ...]] = []
        if self.install or not (target_dir / "node_modules").exists():
            commands.append(("npm", "install"))
        commands.extend(
            [
                ("npm", "run", "typecheck"),
                ("npm", "run", "test"),
                ("npm", "run", "build"),
            ]
        )
        return commands

    def _remediate(self, state: AgentState, attempt: ValidationAttempt) -> list[str]:
        combined_output = "\n".join(result.output for result in attempt.results)
        notes: list[str] = []

        if "Cannot find module" in combined_output or "has no exported member" in combined_output:
            notes.append("Regenerated all planned React files after a missing-module/type export error.")
            for relative_path, (content, purpose) in self.generator.build_files(state.features).items():
                generated = self.file_tool.write_text(state.target_dir, relative_path, content, purpose=purpose)
                if generated not in state.generated_files:
                    state.generated_files.append(generated)

        if "toBeInTheDocument" in combined_output or "toHaveAttribute" in combined_output:
            setup_path = state.target_dir / "src" / "test-setup.ts"
            setup = setup_path.read_text(encoding="utf-8") if setup_path.exists() else ""
            if "@testing-library/jest-dom/vitest" not in setup:
                notes.append("Restored jest-dom matchers in src/test-setup.ts.")
                self.file_tool.write_text(
                    state.target_dir,
                    "src/test-setup.ts",
                    'import "@testing-library/jest-dom/vitest";\n' + setup,
                    purpose="Vitest DOM matchers",
                )

        if not notes:
            notes.append(
                "No automatic fix matched the failure. Retrying once to catch transient install/test issues."
            )

        return notes


def validation_markdown(state: AgentState) -> str:
    lines = ["# Validation Log", ""]
    for attempt in state.validation_attempts:
        lines.append(f"## Attempt {attempt.index}")
        for result in attempt.results:
            status = "pass" if result.ok else "fail"
            lines.append(f"- `{ ' '.join(result.command) }`: {status}")
            if not result.ok and result.output:
                lines.append("")
                lines.append("```text")
                lines.append(result.output[-4000:])
                lines.append("```")
        for note in attempt.remediation_notes:
            lines.append(f"- remediation: {note}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
