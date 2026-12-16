---
name: tech-spec-synthesizer
description: Synthesize Architecture Decision Records (ADRs) and production system design specifications with validated Mermaid diagrams from problem statements or codebase context.
---

# Tech Spec Synthesizer

Use this skill when the user asks for an Architecture Decision Record (ADR), RFC, or system design specification.

## Workflow

1. **Select Template**
   - For architectural trade-offs and decisions, follow `templates/adr_template.md`.
   - For end-to-end service or feature designs, follow `templates/system_design_template.md`.

2. **Draft Diagrams & Trade-offs**
   - Include at least one Mermaid diagram (`flowchart`, `sequenceDiagram`, `stateDiagram-v2`, `classDiagram`, or `erDiagram`) illustrating component boundaries and data flow.
   - Explicitly document alternatives considered, failure modes, observability, and rollback strategy.

3. **Validate Mermaid Syntax**
   - Save the draft Markdown to a temporary file and run:
     `python scripts/check_mermaid.py <draft.md>`
   - Fix any unbalanced brackets, unsupported diagram headers, or empty diagram blocks before returning the final specification.
