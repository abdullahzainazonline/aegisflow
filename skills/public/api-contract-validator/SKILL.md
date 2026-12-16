---
name: api-contract-validator
description: Validate OpenAPI 3.x specifications for missing response schemas, unauthenticated routes, and breaking changes between revisions, and synthesize boundary/fuzz test payloads from JSON Schema definitions.
---

# API Contract Validator

Use this skill when the user asks to validate an OpenAPI 3.x YAML/JSON specification, check for breaking API changes, or generate boundary/fuzz payloads for endpoint testing.

## Workflow

1. **Validate OpenAPI Specification**
   - Execute `python scripts/validate_openapi.py <spec_path>` to check:
     - OpenAPI 3.x version header and `info` / `paths` presence
     - Missing response schemas on `2xx` responses
     - Mutating routes (`POST`, `PUT`, `PATCH`, `DELETE`) lacking security requirements
   - Pass `--baseline <old_spec_path>` to detect breaking changes (removed paths/methods, newly required fields).

2. **Synthesize Edge-Case Payloads**
   - Execute `python scripts/generate_fuzz_cases.py <spec_path>` to produce boundary test cases (empty strings, max/min integers, nullables, invalid enum values) for every request body schema.

3. **Report & Remediate**
   - Present validation errors and warnings grouped by endpoint path and HTTP method, along with ready-to-run `curl`/pytest payload examples.
