# Skill authoring criteria

A skill is a focused workflow, not a persona or a collection of generic advice.

## Discovery

- Use a short kebab-case name.
- Make the description state what the skill does, when it applies, and an important exclusion when adjacent requests could be misrouted.
- Keep activation metadata concise because it is evaluated before the full instructions are loaded.

## Instructions

- Define expected inputs, observable steps, output, and stopping conditions.
- Preserve the user's explicit intent and authorization boundaries.
- Prefer deterministic scripts for repeated calculations or file transformations.
- Put conditional schemas, policies, and examples in `references/` and link them from `SKILL.md`.

## Evaluation

Test explicit and implicit activation, incomplete inputs, a nearby request that should not activate, and a failure case where the skill must not invent information or take unsupported action.

Sources: OpenAI Developers, “Build skills” and “Testing Agent Skills Systematically with Evals”.
