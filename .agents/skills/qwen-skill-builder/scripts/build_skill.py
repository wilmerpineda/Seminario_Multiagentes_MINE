"""Generate an instruction-first Agent Skill with a local Qwen model."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import tempfile
from pathlib import Path
from typing import Callable

from pydantic import BaseModel, Field, field_validator


NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
PLACEHOLDERS = ("TODO", "TBD", "<fill", "your skill")


class SkillBrief(BaseModel):
    name: str
    user_goal: str = Field(min_length=12)
    triggers: list[str] = Field(min_length=1)
    inputs: list[str] = Field(min_length=1)
    outputs: list[str] = Field(min_length=1)
    constraints: list[str] = Field(default_factory=list)
    test_cases: list[str] = Field(min_length=2)

    @field_validator("name")
    @classmethod
    def valid_name(cls, value: str) -> str:
        if len(value) > 63 or not NAME_PATTERN.fullmatch(value):
            raise ValueError("name must be kebab-case and at most 63 characters")
        return value


class SkillSpec(BaseModel):
    name: str
    description: str = Field(min_length=20, max_length=500)
    instructions_markdown: str = Field(min_length=80)
    references: dict[str, str] = Field(default_factory=dict)


def _system_prompt() -> str:
    return (
        "You design focused Agent Skills. Return JSON matching the supplied schema. "
        "The description must explain what the skill does and when it applies. "
        "Instructions must state inputs, workflow, output, stopping conditions, constraints, "
        "and evaluation prompts. Put all of those sections in instructions_markdown, not in "
        "references. Usually return references as an empty object. If a separate reference is "
        "essential, every references key must be a safe filename ending in .md and its value "
        "must be complete Markdown content. Never produce executable code."
    )


def qwen_generate(brief: SkillBrief, model: str) -> SkillSpec:
    import ollama

    response = ollama.chat(
        model=model,
        messages=[
            {"role": "system", "content": _system_prompt()},
            {"role": "user", "content": brief.model_dump_json(indent=2)},
        ],
        format=SkillSpec.model_json_schema(),
        options={"temperature": 0.1},
        think=False,
    )
    return SkillSpec.model_validate_json(response["message"]["content"])


def fixture_generate(brief: SkillBrief, _model: str) -> SkillSpec:
    constraints = "\n".join(f"- {item}" for item in brief.constraints) or "- Preserve user intent and stop when required inputs are missing."
    tests = "\n".join(f"- {item}" for item in brief.test_cases)
    instructions = f"""# {brief.name}

Use this skill for the following goal: {brief.user_goal}

## Inputs

{chr(10).join(f'- {item}' for item in brief.inputs)}

## Workflow

1. Confirm every required input.
2. Perform the requested workflow using only authorized resources.
3. Verify the result against the requested output before returning it.

## Output

{chr(10).join(f'- {item}' for item in brief.outputs)}

## Constraints

{constraints}

## Evaluation prompts

{tests}
"""
    return SkillSpec(
        name=brief.name,
        description=f"Support {brief.user_goal.rstrip('.')} when a user requests this repeatable workflow.",
        instructions_markdown=instructions,
    )


def validate_spec(brief: SkillBrief, spec: SkillSpec) -> list[str]:
    errors: list[str] = []
    if spec.name != brief.name:
        errors.append("Generated name does not match the requested name.")
    if not NAME_PATTERN.fullmatch(spec.name):
        errors.append("Generated name is not valid kebab-case.")
    combined = f"{spec.description}\n{spec.instructions_markdown}"
    if any(marker.lower() in combined.lower() for marker in PLACEHOLDERS):
        errors.append("Generated content contains unfinished placeholders.")
    for filename, content in spec.references.items():
        candidate = Path(filename)
        if candidate.name != filename or candidate.suffix.lower() != ".md":
            errors.append(f"Unsafe reference filename: {filename}")
        if len(content.strip()) < 20:
            errors.append(f"Reference is too short: {filename}")
    return errors


def build_skill(
    brief: SkillBrief,
    output_root: Path,
    model: str = "qwen3:1.7b",
    generator: Callable[[SkillBrief, str], SkillSpec] = qwen_generate,
) -> dict[str, object]:
    output_root = output_root.resolve()
    output_root.mkdir(parents=True, exist_ok=True)
    destination = (output_root / brief.name).resolve()
    if destination.parent != output_root:
        raise ValueError("Destination escapes the authorized output root.")
    if destination.exists():
        raise FileExistsError(f"Destination already exists: {destination}")

    spec = generator(brief, model)
    errors = validate_spec(brief, spec)
    if errors:
        raise ValueError("Invalid generated skill: " + " ".join(errors))

    temporary = Path(tempfile.mkdtemp(prefix=f".{brief.name}-", dir=output_root))
    try:
        frontmatter = f"---\nname: {spec.name}\ndescription: {spec.description.strip()}\n---\n\n"
        (temporary / "SKILL.md").write_text(
            frontmatter + spec.instructions_markdown.strip() + "\n", encoding="utf-8"
        )
        if spec.references:
            reference_dir = temporary / "references"
            reference_dir.mkdir()
            for filename, content in spec.references.items():
                (reference_dir / filename).write_text(content.strip() + "\n", encoding="utf-8")
        report = {
            "valid": True,
            "skill": brief.name,
            "model": model,
            "files": sorted(str(path.relative_to(temporary)).replace("\\", "/") for path in temporary.rglob("*") if path.is_file()),
            "review_required": True,
        }
        (temporary / "validation-report.json").write_text(
            json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        temporary.rename(destination)
        return {**report, "path": str(destination)}
    except Exception:
        shutil.rmtree(temporary, ignore_errors=True)
        raise


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--brief", required=True)
    parser.add_argument("--output-root", required=True)
    parser.add_argument("--model", default="qwen3:1.7b")
    parser.add_argument("--fixture", action="store_true", help="Use a labeled deterministic classroom fallback.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    brief = SkillBrief.model_validate_json(Path(args.brief).read_text(encoding="utf-8"))
    result = build_skill(
        brief,
        Path(args.output_root),
        model="offline-course-fixture" if args.fixture else args.model,
        generator=fixture_generate if args.fixture else qwen_generate,
    )
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
