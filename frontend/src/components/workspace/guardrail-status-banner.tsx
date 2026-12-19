"use client";

import { ShieldAlert, ShieldCheck } from "lucide-react";

import { cn } from "@/lib/utils";

export interface GuardrailStatusBannerProps {
  safe: boolean;
  riskLevel?: "none" | "medium" | "high";
  matchedRules?: string[];
  className?: string;
}

export function GuardrailStatusBanner({
  safe,
  riskLevel = "none",
  matchedRules = [],
  className,
}: GuardrailStatusBannerProps) {
  return (
    <div
      className={cn(
        "flex items-center justify-between gap-2 rounded-lg border px-3 py-2 text-xs",
        safe
          ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-400"
          : "border-amber-500/40 bg-amber-500/10 text-amber-300",
        className,
      )}
      data-testid="guardrail-status-banner"
    >
      <div className="flex items-center gap-2 font-medium">
        {safe ? (
          <ShieldCheck className="size-4 shrink-0" aria-hidden="true" />
        ) : (
          <ShieldAlert className="size-4 shrink-0" aria-hidden="true" />
        )}
        <span>{safe ? "Guardrails Clear" : `Guardrail Alert (${riskLevel})`}</span>
      </div>
      {!safe && matchedRules.length > 0 && (
        <span className="truncate font-mono opacity-80">{matchedRules.join(", ")}</span>
      )}
    </div>
  );
}
