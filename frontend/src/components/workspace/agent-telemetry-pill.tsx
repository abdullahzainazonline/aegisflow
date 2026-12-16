"use client";

import { Activity } from "lucide-react";

import { cn } from "@/lib/utils";

export type AgentRunStatus = "idle" | "running" | "degraded";

export interface AgentTelemetryPillProps {
  modelTier?: string;
  status?: AgentRunStatus;
  className?: string;
}

const STATUS_LABELS: Record<AgentRunStatus, string> = {
  idle: "Ready",
  running: "Active",
  degraded: "Degraded",
};

export function AgentTelemetryPill({
  modelTier = "planner-fast",
  status = "idle",
  className,
}: AgentTelemetryPillProps) {
  return (
    <div
      className={cn(
        "aegis-telemetry-pill inline-flex items-center gap-1.5 rounded-full border px-2 py-0.5 text-[11px] font-medium tracking-tight",
        className,
      )}
      title={`AegisFlow tier: ${modelTier} (${STATUS_LABELS[status]})`}
      data-testid="agent-telemetry-pill"
    >
      <Activity className="size-3 shrink-0" aria-hidden="true" />
      <span className="truncate font-mono">{modelTier}</span>
      <span className="opacity-60">•</span>
      <span>{STATUS_LABELS[status]}</span>
    </div>
  );
}
