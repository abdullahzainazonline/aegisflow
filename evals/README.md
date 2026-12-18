# AegisFlow Deterministic Evaluation Suite

The `evals/` harness measures AegisFlow's structural accuracy, latency, and token efficiency across 20 golden tasks spanning four domains:

1. **Security Audits** (`repo-security-auditor`)
2. **OpenAPI Validation** (`api-contract-validator`)
3. **ADR Synthesis** (`tech-spec-synthesizer`)
4. **Incident RCA** (`incident-root-cause-analyzer`)

## Running Evaluations

```bash
# Offline deterministic dry-run (no API keys required)
python evals/run_benchmarks.py --dry-run

# Live execution against DeerFlowClient (requires .env provider keys)
python evals/run_benchmarks.py --live
```
