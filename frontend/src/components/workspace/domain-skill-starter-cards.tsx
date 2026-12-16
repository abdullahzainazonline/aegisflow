"use client";

import { Activity, FileCode2, FileText, ShieldCheck } from "lucide-react";

import { cn } from "@/lib/utils";

export interface DomainSkillStarter {
  id: string;
  title: string;
  description: string;
  prompt: string;
  badge: string;
  icon: "security" | "api" | "adr" | "incident";
}

export const AEGIS_DOMAIN_STARTERS: DomainSkillStarter[] = [
  {
    id: "repo-security-auditor",
    title: "Security Audit",
    description: "Scan codebase for leaked secrets, high-entropy keys & unpinned deps",
    prompt: "Run repo-security-auditor on the current workspace and generate a severity-ranked Markdown report.",
    badge: "Security",
    icon: "security",
  },
  {
    id: "api-contract-validator",
    title: "API Validation",
    description: "Lint OpenAPI 3.x schemas, detect breaking diffs & generate fuzz cases",
    prompt: "Use api-contract-validator to lint our OpenAPI specification and synthesize boundary payloads.",
    badge: "Contracts",
    icon: "api",
  },
  {
    id: "tech-spec-synthesizer",
    title: "ADR Synthesis",
    description: "Draft Architecture Decision Records with validated Mermaid diagrams",
    prompt: "Use tech-spec-synthesizer to draft an ADR with Mermaid architecture diagrams and rollback plan.",
    badge: "Architecture",
    icon: "adr",
  },
  {
    id: "incident-root-cause-analyzer",
    title: "Incident RCA",
    description: "Correlate multi-service logs, trace IDs & build anomaly timelines",
    prompt: "Run incident-root-cause-analyzer on the service logs to cluster errors and draft a postmortem.",
    badge: "Reliability",
    icon: "incident",
  },
];

function StarterIcon({ kind }: { kind: DomainSkillStarter["icon"] }) {
  switch (kind) {
    case "security":
      return <ShieldCheck className="size-4 text-emerald-500" aria-hidden="true" />;
    case "api":
      return <FileCode2 className="size-4 text-emerald-500" aria-hidden="true" />;
    case "adr":
      return <FileText className="size-4 text-emerald-500" aria-hidden="true" />;
    case "incident":
      return <Activity className="size-4 text-emerald-500" aria-hidden="true" />;
  }
}

export function DomainSkillStarterCards({
  onSelectPrompt,
  className,
}: {
  onSelectPrompt?: (prompt: string) => void;
  className?: string;
}) {
  return (
    <div
      className={cn(
        "mt-4 grid w-full max-w-3xl grid-cols-1 gap-2.5 text-left sm:grid-cols-2",
        className,
      )}
      data-testid="domain-skill-starter-cards"
    >
      {AEGIS_DOMAIN_STARTERS.map((item) => (
        <button
          key={item.id}
          type="button"
          onClick={() => onSelectPrompt?.(item.prompt)}
          className="group border-border/70 bg-card/60 hover:border-emerald-500/50 hover:bg-card flex flex-col gap-1.5 rounded-xl border p-3.5 text-left transition-colors"
        >
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2 font-medium text-sm">
              <StarterIcon kind={item.icon} />
              <span>{item.title}</span>
            </div>
            <span className="aegis-telemetry-pill rounded-full border px-2 py-0.5 text-[10px] font-medium">
              {item.badge}
            </span>
          </div>
          <p className="text-muted-foreground text-xs leading-relaxed">
            {item.description}
          </p>
        </button>
      ))}
    </div>
  );
}
