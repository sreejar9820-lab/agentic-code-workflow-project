from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Callable

from .models import CommandResult, GeneratedFile


class FileTool:
    """Discrete file-system actions used by the agent."""

    def __init__(self, *, dry_run: bool = False, log: Callable[[str], None] = print) -> None:
        self.dry_run = dry_run
        self.log = log

    def prepare_target(self, target_dir: Path) -> None:
        target_dir = target_dir.resolve()
        self.log(f"[tool:file] inspect existing boilerplate project {target_dir}")

        required_paths = [
            "package.json",
            "src/main.tsx",
            "src/graphql/queries.ts",
            "src/mocks/handlers.ts",
            "src/types.ts",
        ]
        missing = [path for path in required_paths if not (target_dir / path).exists()]
        if missing:
            joined = ", ".join(missing)
            raise FileNotFoundError(f"{target_dir} is missing expected boilerplate files: {joined}")

    def write_text(self, root: Path, relative_path: str, content: str, *, purpose: str) -> GeneratedFile:
        destination = root / relative_path
        normalized = content.rstrip() + "\n"
        self.log(f"[tool:file] write {relative_path}")
        if not self.dry_run:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(normalized, encoding="utf-8")
        return GeneratedFile(path=destination, purpose=purpose)

class ShellTool:
    """Runs validation commands as explicit agent tool calls."""

    def __init__(self, *, dry_run: bool = False, log: Callable[[str], None] = print) -> None:
        self.dry_run = dry_run
        self.log = log

    def run(self, command: tuple[str, ...], cwd: Path, *, timeout_seconds: int = 120) -> CommandResult:
        rendered = " ".join(command)
        self.log(f"[tool:shell] {rendered}")
        if self.dry_run:
            return CommandResult(command, cwd, 0, "(dry run)", "")

        try:
            completed = subprocess.run(
                command,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
                check=False,
            )
            return CommandResult(
                command=command,
                cwd=cwd,
                returncode=completed.returncode,
                stdout=completed.stdout,
                stderr=completed.stderr,
            )
        except FileNotFoundError as exc:
            return CommandResult(
                command=command,
                cwd=cwd,
                returncode=127,
                stdout="",
                stderr=f"Executable not found: {exc.filename}",
            )
        except subprocess.TimeoutExpired as exc:
            output = exc.output if isinstance(exc.output, str) else ""
            error = exc.stderr if isinstance(exc.stderr, str) else ""
            return CommandResult(
                command=command,
                cwd=cwd,
                returncode=124,
                stdout=output,
                stderr=error or f"Command timed out after {timeout_seconds} seconds.",
            )
