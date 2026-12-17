"use client";

import { Check, Copy, Download } from "lucide-react";
import { useCallback, useState } from "react";

import { cn } from "@/lib/utils";

export interface ArtifactInspectorToolbarProps {
  title: string;
  content: string;
  className?: string;
}

function triggerDownload(filename: string, text: string, mimeType: string) {
  const blob = new Blob([text], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}

export function ArtifactInspectorToolbar({
  title,
  content,
  className,
}: ArtifactInspectorToolbarProps) {
  const [copied, setCopied] = useState(false);

  const safeSlug = title
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "") || "aegisflow-artifact";

  const handleCopy = useCallback(async () => {
    try {
      await navigator.clipboard.writeText(content);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      setCopied(false);
    }
  }, [content]);

  const handleExportMarkdown = useCallback(() => {
    triggerDownload(`${safeSlug}.md`, content, "text/markdown;charset=utf-8");
  }, [content, safeSlug]);

  const handleExportJson = useCallback(() => {
    const payload = JSON.stringify({ title, exportedAt: new Date().toISOString(), content }, null, 2);
    triggerDownload(`${safeSlug}.json`, payload, "application/json;charset=utf-8");
  }, [content, safeSlug, title]);

  return (
    <div
      className={cn(
        "border-border/70 bg-muted/40 flex items-center justify-between gap-2 rounded-lg border px-2.5 py-1.5 text-xs",
        className,
      )}
      data-testid="artifact-inspector-toolbar"
    >
      <span className="text-muted-foreground truncate font-medium">{title}</span>
      <div className="flex items-center gap-1.5">
        <button
          type="button"
          onClick={handleCopy}
          className="hover:bg-accent inline-flex items-center gap-1 rounded px-2 py-1 transition-colors"
        >
          {copied ? <Check className="size-3.5 text-emerald-500" /> : <Copy className="size-3.5" />}
          <span>{copied ? "Copied" : "Copy"}</span>
        </button>
        <button
          type="button"
          onClick={handleExportMarkdown}
          className="hover:bg-accent inline-flex items-center gap-1 rounded px-2 py-1 transition-colors"
        >
          <Download className="size-3.5" />
          <span>.md</span>
        </button>
        <button
          type="button"
          onClick={handleExportJson}
          className="hover:bg-accent inline-flex items-center gap-1 rounded px-2 py-1 transition-colors"
        >
          <Download className="size-3.5" />
          <span>.json</span>
        </button>
      </div>
    </div>
  );
}
