"use client";

import { MessageSquare } from "lucide-react";

const SUGGESTIONS = [
  "What ML concepts have I documented?",
  "Summarize my recent meetings",
  "Find connections between my research notes",
  "What are the key takeaways from my reading?",
];

interface SuggestedPromptsProps {
  onSelect: (prompt: string) => void;
}

export function SuggestedPrompts({ onSelect }: SuggestedPromptsProps) {
  return (
    <div className="flex flex-1 flex-col items-center justify-center gap-6 p-8">
      <div className="flex size-16 items-center justify-center rounded-full bg-muted">
        <MessageSquare className="size-8 text-gold" />
      </div>
      <div className="text-center">
        <h2 className="text-lg font-medium text-foreground">
          Start a conversation
        </h2>
        <p className="mt-1 text-sm text-muted-foreground">
          Ask questions about your knowledge base
        </p>
      </div>
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 max-w-lg w-full">
        {SUGGESTIONS.map((prompt) => (
          <button
            key={prompt}
            onClick={() => onSelect(prompt)}
            className="rounded-xl border border-border/50 bg-background p-4 text-left text-sm text-muted-foreground transition-colors hover:border-border hover:bg-muted/50 hover:text-foreground"
          >
            {prompt}
          </button>
        ))}
      </div>
    </div>
  );
}
