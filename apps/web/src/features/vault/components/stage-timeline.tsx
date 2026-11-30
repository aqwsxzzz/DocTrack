import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { formatDate } from "@/lib/format";
import { getStageFileUrl } from "../api/vault-api";
import type { StageEvent } from "../types/vault-types";

async function downloadStageFile(originalId: string, eventId: string): Promise<void> {
  try {
    window.open(await getStageFileUrl(originalId, eventId), "_blank", "noopener");
  } catch {
    toast.error("No se pudo descargar el archivo");
  }
}

export function StageTimeline({
  originalId,
  events,
}: {
  originalId: string;
  events: StageEvent[];
}): React.JSX.Element {
  return (
    <ol className="space-y-4 border-l pl-4">
      {events.map((event) => (
        <li key={event.id} className="space-y-0.5">
          <p className="font-medium">{event.stage}</p>
          <p className="text-sm text-muted-foreground">
            {formatDate(event.occurred_at)}
            {event.performed_by_display && ` · ${event.performed_by_display}`}
            {" · registrado por "}
            {event.recorded_by_name ?? "—"}
          </p>
          {event.note && <p className="text-sm">{event.note}</p>}
          {event.filename && (
            <Button
              variant="outline"
              size="sm"
              onClick={() => downloadStageFile(originalId, event.id)}
            >
              Descargar {event.filename}
            </Button>
          )}
        </li>
      ))}
    </ol>
  );
}
