---
name: qwen-skill-builder
description: Create a new instruction-first Agent Skill from a structured brief by using a local Qwen model for drafting and deterministic validation for files. Use for authoring new reusable skills, not for editing unrelated code or generating arbitrary executable scripts.
---

# Qwen skill builder

Create a bounded draft, validate it, and make the human review visible. Qwen proposes instructional content; the bundled script controls paths and file creation.

## Workflow

1. Collect a JSON brief with the skill name, user goal, triggers, inputs, outputs, constraints, and test cases.
2. Read [references/skill-authoring.md](references/skill-authoring.md) when reviewing activation boundaries or supporting resources.
3. Run `scripts/build_skill.py` with an explicit output root. Use `--fixture` only for a clearly labeled offline classroom fallback.
4. Inspect the generated `SKILL.md` and `validation-report.json`.
5. Test direct, indirect, incomplete, and negative requests before treating the skill as reusable.

## Command

```powershell
python .agents/skills/qwen-skill-builder/scripts/build_skill.py `
  --brief classroom/skill-brief.json `
  --output-root generated-skills `
  --model qwen3:1.7b
```

The builder refuses unsafe names, path traversal, malformed specifications, placeholders, and existing destinations. It creates Markdown instructions and optional Markdown references only. Do not bypass the no-overwrite rule or use model output as executable code without a separate review and authorization step.
