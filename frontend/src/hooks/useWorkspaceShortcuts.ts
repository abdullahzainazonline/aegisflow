"use client";

import { useEffect } from "react";

export interface WorkspaceShortcutHandlers {
  onOpenCommandPalette?: () => void;
  onEscape?: () => void;
  enabled?: boolean;
}

export function useWorkspaceShortcuts({
  onOpenCommandPalette,
  onEscape,
  enabled = true,
}: WorkspaceShortcutHandlers) {
  useEffect(() => {
    if (!enabled) {
      return;
    }

    function handleKeyDown(event: KeyboardEvent) {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        onOpenCommandPalette?.();
        return;
      }
      if (event.key === "Escape") {
        onEscape?.();
      }
    }

    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [enabled, onEscape, onOpenCommandPalette]);
}
