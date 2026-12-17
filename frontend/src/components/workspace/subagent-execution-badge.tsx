"use client";

import { Cpu, Shield, Terminal } from "lucide-react";

import { cn } from "@/lib/utils";

export type SubagentPhase = "queued" | "sandbox_exec" | "skill_eval" | "completed" | "failed";

export interface SubagentExecutionBadgeProps {
  phase: SubagentPhase;
  skillName?: string;
  sandboxId?: string;
  className?: string;
}

const PHASE_LABELS: Record<SubagentPhase, string> = {
  queued: "Queued",
  sandbox_exec: "Sandbox Exec",
  skill_eval: "Skill Active",
  completed: "Completed",
  failed: "Failed",
};

const PHASE_STYLES: Record<SubagentPhase, string> = {
  queued: "border-slate-500/30 bg-slate-500/10 text-slate-400",
  sandbox_exec: "border-amber-500/30 bg-amber-500/10 text-amber-400",
  skill_eval: "border-emerald-500/30 bg-emerald-500/10 text-emerald-400",
  completed: "border-emerald-600/30 bg-emerald-600/15 text-emerald-500",
  failed: "border-rose-500/30 bg-rose-500/10 text-rose-400",
};

export function SubagentExecutionBadge({
  phase,
  skillName,
  sandboxId,
  className,
}: SubagentExecutionBadgeProps) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[11px] font-medium",
        PHASE_STYLES[phase],
        className,
      )}
      data-testid="subagent-execution-badge"
    >
      {phase === "sandbox_exec" ? (
        <Terminal className="size-3" aria-hidden="true" />
      ) : phase === "skill_eval" ? (
        <Shield className="size-3" aria-hidden="true" />
      ) : (
        <Cpu className="size-3" aria-hidden="true" />
      )}
      <span>{PHASE_LABELS[phase]}</span>
      {skillName && <span className="font-mono opacity-80">• {skillName}</span>}
      {sandboxId && <span className="font-mono opacity-60">[{sandboxId}]</span>}
    </span>
  );
}
