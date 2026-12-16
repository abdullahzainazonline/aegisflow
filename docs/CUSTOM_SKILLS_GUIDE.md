# AegisFlow Custom Domain Skills Guide

AegisFlow ships four domain-specific autonomous skill packages under `skills/public/`, each paired with deterministic Python helper scripts and unit tests.

## 1. `repo-security-auditor`

- **Location:** `skills/public/repo-security-auditor/`
- **Trigger Prompt:** *"Audit this repository for leaked API keys, high-entropy credentials, and unpinned dependencies, and produce a severity-ranked report."*
- **CLI Helpers:**
  - `python skills/public/repo-security-auditor/scripts/audit_repo.py <target_dir> --output findings.json`
  - `python skills/public/repo-security-auditor/scripts/format_report.py findings.json --format markdown`

## 2. `api-contract-validator`

- **Location:** `skills/public/api-contract-validator/`
- **Trigger Prompt:** *"Validate `openapi.yaml` for missing response schemas, unauthenticated mutating routes, and breaking changes against `openapi.v1.yaml`, then generate boundary payloads."*
- **CLI Helpers:**
  - `python skills/public/api-contract-validator/scripts/validate_openapi.py <spec.yaml> [--baseline old.yaml]`
  - `python skills/public/api-contract-validator/scripts/generate_fuzz_cases.py <spec.yaml>`

## 3. `tech-spec-synthesizer`

- **Location:** `skills/public/tech-spec-synthesizer/`
- **Trigger Prompt:** *"Draft an Architecture Decision Record (ADR) for migrating to tiered model routing, including a validated Mermaid diagram and rollback plan."*
- **Templates & CLI Helpers:**
  - `skills/public/tech-spec-synthesizer/templates/adr_template.md`
  - `skills/public/tech-spec-synthesizer/templates/system_design_template.md`
  - `python skills/public/tech-spec-synthesizer/scripts/check_mermaid.py <draft.md>`

## 4. `incident-root-cause-analyzer`

- **Location:** `skills/public/incident-root-cause-analyzer/`
- **Trigger Prompt:** *"Analyze the attached multi-service logs, cluster recurring error signatures, correlate failing trace IDs, and write a blameless postmortem."*
- **CLI Helpers:**
  - `python skills/public/incident-root-cause-analyzer/scripts/parse_logs.py <log_file_or_dir>`

## Registry Integrity Verification

```bash
python -m unittest tests/test_skill_registry.py -v
```
