# System Design: <Feature / Service Name>

## 1. Overview & Goals

- **Problem Statement:** ...
- **Non-Goals:** ...
- **SLOs / Latency Targets:** ...

## 2. High-Level Architecture

```mermaid
sequenceDiagram
    participant Caller
    participant Gateway
    participant Worker
    Caller->>Gateway: Request
    Gateway->>Worker: Dispatch task
    Worker-->>Gateway: Result + Telemetry
    Gateway-->>Caller: Response
```

## 3. Data Model & API Contracts

Define key schemas, endpoints, and backward-compatibility guarantees.

## 4. Failure Modes, Observability & Security

- **Failure Modes & Retries:** ...
- **Metrics & Alerts:** ...
- **Auth & Isolation:** ...

## 5. Rollout & Verification Plan

1. Unit & integration tests
2. Canary deployment & telemetry check
3. Full rollout
