import {
  StickyNote,
  Lightbulb,
  FlaskConical,
  Handshake,
  Code,
  FileText,
  BookOpen,
  User,
  type LucideIcon,
} from "lucide-react";
import { cn } from "@/lib/utils";

const NODE_TYPE_CONFIG: Record<
  string,
  { icon: LucideIcon; color: string; bg: string }
> = {
  note: { icon: StickyNote, color: "text-amber-400", bg: "bg-amber-400/10" },
  idea: { icon: Lightbulb, color: "text-purple-400", bg: "bg-purple-400/10" },
  research: { icon: FlaskConical, color: "text-green-400", bg: "bg-green-400/10" },
  meeting: { icon: Handshake, color: "text-orange-400", bg: "bg-orange-400/10" },
  code: { icon: Code, color: "text-amber-400", bg: "bg-amber-400/10" },
  article: { icon: FileText, color: "text-cyan-400", bg: "bg-cyan-400/10" },
  book: { icon: BookOpen, color: "text-rose-400", bg: "bg-rose-400/10" },
  person: { icon: User, color: "text-purple-400", bg: "bg-purple-400/10" },
};

interface NodeBadgeProps {
  nodeType: string;
  className?: string;
  showLabel?: boolean;
}

export function NodeBadge({ nodeType, className, showLabel = true }: NodeBadgeProps) {
  const config = NODE_TYPE_CONFIG[nodeType] || NODE_TYPE_CONFIG.note;
  const Icon = config.icon;

  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 rounded-md px-2 py-0.5 text-xs font-medium",
        config.bg,
        config.color,
        className
      )}
    >
      <Icon className="size-3" />
      {showLabel && <span className="capitalize">{nodeType}</span>}
    </span>
  );
}

export { NODE_TYPE_CONFIG };
