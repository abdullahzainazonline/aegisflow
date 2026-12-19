"use client";

import { Coins } from "lucide-react";

import { cn } from "@/lib/utils";

export interface ModelCostSummaryCardProps {
  totalUsd: number;
  byTier: Record<string, number>;
  currency?: string;
  className?: string;
}

export function ModelCostSummaryCard({
  totalUsd,
  byTier,
  currency = "USD",
  className,
}: ModelCostSummaryCardProps) {
  const entries = Object.entries(byTier);
  return (
    <div
      className={cn(
        "border-border/70 bg-card/70 flex flex-col gap-2 rounded-xl border p-3 text-xs",
        className,
      )}
      data-testid="model-cost-summary-card"
    >
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-1.5 font-medium">
          <Coins className="size-3.5 text-emerald-500" aria-hidden="true" />
          <span>Estimated Run Cost</span>
        </div>
        <span className="font-mono font-semibold text-emerald-500">
          {currency} {totalUsd.toFixed(4)}
        </span>
      </div>
      {entries.length > 0 && (
        <div className="grid grid-cols-1 gap-1 border-t border-border/50 pt-2">
          {entries.map(([tier, cost]) => (
            <div key={tier} className="text-muted-foreground flex items-center justify-between">
              <span className="font-mono">{tier}</span>
              <span className="font-mono">{cost.toFixed(4)}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
