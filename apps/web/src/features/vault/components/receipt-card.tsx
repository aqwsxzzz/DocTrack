import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { getStageFileUrl } from "../api/vault-api";
import { useCustodyQuery } from "../api/vault-queries";
import type { Original } from "../types/vault-types";
import { AddCustodyForm } from "./add-custody-form";
import { CustodyTimeline } from "./custody-timeline";

async function downloadReceipt(originalId: string, eventId: string): Promise<void> {
  try {
    window.open(await getStageFileUrl(originalId, eventId), "_blank", "noopener");
  } catch {
    toast.error("No se pudo descargar el recibo");
  }
}

/** Who holds the delivery receipt now, and its hand-over history. */
export function ReceiptCard({
  original,
  canEdit,
}: {
  original: Original;
  canEdit: boolean;
}): React.JSX.Element {
  const custodyQuery = useCustodyQuery(original.id);
  const receiptEventId = original.receipt_event_id;
  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">Recibo de entrega</CardTitle>
        <CardDescription>
          Lo tiene: {original.current_holder ?? "Sin registro"}
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        {receiptEventId ? (
          <Button
            variant="outline"
            size="sm"
            onClick={() => downloadReceipt(original.id, receiptEventId)}
          >
            Descargar recibo escaneado
          </Button>
        ) : (
          <p className="text-sm text-muted-foreground">Sin recibo escaneado.</p>
        )}
        {canEdit && <AddCustodyForm originalId={original.id} />}
        {custodyQuery.isPending ? (
          <p className="text-sm text-muted-foreground">Cargando…</p>
        ) : custodyQuery.isError ? (
          <p className="text-sm text-destructive">No se pudo cargar el historial.</p>
        ) : (
          <CustodyTimeline events={custodyQuery.data} />
        )}
      </CardContent>
    </Card>
  );
}
