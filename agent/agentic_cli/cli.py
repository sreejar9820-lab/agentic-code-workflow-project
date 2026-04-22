from __future__ import annotations

import argparse
from pathlib import Path

from . import __version__
from .generator import ReactAppGenerator
from .models import AgentState
from .planner import Planner
from .tools import FileTool, ShellTool
from .validator import Validator, validation_markdown


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    target_dir = args.target.resolve()
    spec = load_spec(args)

    def log(message: str) -> None:
        if not args.quiet:
            print(message)

    planner = Planner()
    features, tasks = planner.plan(spec)
    state = AgentState(
        spec=spec,
        target_dir=target_dir,
        features=features,
        tasks=tasks,
    )

    file_tool = FileTool(dry_run=args.dry_run, log=log)
    shell_tool = ShellTool(dry_run=args.dry_run, log=log)
    generator = ReactAppGenerator()

    log("[agent] planning complete")
    if args.print_plan or args.dry_run:
        print(state.plan_markdown())

    file_tool.prepare_target(target_dir)
    state.generated_files.append(
        file_tool.write_text(target_dir, "AGENT_PLAN.md", state.plan_markdown(), purpose="Agent plan")
    )
    state.generated_files.append(
        file_tool.write_text(target_dir, "SPEC.md", spec, purpose="Natural-language input spec")
    )

    for relative_path, (content, purpose) in generator.build_files(features).items():
        state.generated_files.append(file_tool.write_text(target_dir, relative_path, content, purpose=purpose))

    validator = Validator(
        shell=shell_tool,
        file_tool=file_tool,
        generator=generator,
        install=not args.skip_install,
    )

    validation_ok = True
    if not args.no_validate:
        validation_ok = validator.validate(state, max_retries=args.max_retries)
        state.generated_files.append(
            file_tool.write_text(
                target_dir,
                "VALIDATION.md",
                validation_markdown(state),
                purpose="Validation and retry log",
            )
        )
    else:
        log("[agent] validation skipped")

    log(f"[agent] generated {len(state.generated_files)} files")
    if validation_ok:
        log(f"[agent] done: {target_dir}")
        return 0

    log("[agent] validation failed; see generated VALIDATION.md for details")
    return 1


def build_parser() -> argparse.ArgumentParser:
    default_target = default_target_dir()
    parser = argparse.ArgumentParser(
        prog="agent-cli",
        description="Generate the Car Inventory Manager through a small agentic workflow.",
    )
    parser.add_argument(
        "--spec-file",
        type=Path,
        help="Path to a natural-language product spec.",
    )
    parser.add_argument(
        "--spec",
        help="Inline natural-language product spec. Ignored when --spec-file is supplied.",
    )
    parser.add_argument(
        "--target",
        "--source",
        dest="target",
        type=Path,
        default=default_target,
        help=f"Existing boilerplate project to update in place. Defaults to {default_target}.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Accepted for compatibility; generated files are overwritten in the target.",
    )
    parser.add_argument(
        "--max-retries",
        type=int,
        default=1,
        help="Number of validation repair attempts after the initial run.",
    )
    parser.add_argument(
        "--skip-install",
        action="store_true",
        help="Do not run npm install before validation.",
    )
    parser.add_argument(
        "--no-validate",
        action="store_true",
        help="Generate files without running typecheck, test, and build.",
    )
    parser.add_argument(
        "--print-plan",
        action="store_true",
        help="Print the task plan before writing the app.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print planned actions without writing files or running commands.",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Only print the plan when --print-plan is used.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def default_target_dir() -> Path:
    agent_root = Path(__file__).resolve().parents[1]
    sibling_boilerplate = agent_root.parent / "Fullstack-Coding-Challenge-main"
    if sibling_boilerplate.exists():
        return sibling_boilerplate
    return Path.cwd()


def load_spec(args: argparse.Namespace) -> str:
    if args.spec_file:
        return args.spec_file.read_text(encoding="utf-8")

    if args.spec:
        return args.spec

    return (
        "Build a Car Inventory Manager using React, TypeScript, Apollo Client, Material UI, "
        "and MSW. It should fetch cars with GetCars, add cars with AddCar, render responsive "
        "mobile/tablet/desktop images, filter by model and year, sort by make or year, extract "
        "GraphQL and filtering logic into custom hooks, and include unit tests."
    )
