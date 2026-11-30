import { cn } from "@/lib/utils";
import { FIANZA_STAGES, type FianzaStage } from "../types/vault-types";

/** The five lifecycle steps, with the done ones and the current one marked. */
export function StageProgress({
  current,
}: {
  current: FianzaStage;
}): React.JSX.Element {
  const currentIndex = FIANZA_STAGES.indexOf(current);
  return (
    <ol className="grid gap-2 text-sm sm:grid-cols-5">
      {FIANZA_STAGES.map((stage, index) => (
        <li
          key={stage}
          aria-current={index === currentIndex ? "step" : undefined}
          className={cn(
            "rounded-md border px-3 py-2",
            index < currentIndex && "text-muted-foreground",
            index === currentIndex && "border-primary font-semibold",
            index > currentIndex && "border-dashed text-muted-foreground",
          )}
        >
          <span className="block text-xs">Paso {index + 1}</span>
          {stage}
        </li>
      ))}
    </ol>
  );
}
