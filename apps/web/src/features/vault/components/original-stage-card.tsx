import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { useStagesQuery } from "../api/vault-queries";
import type { Original } from "../types/vault-types";
import { AdvanceStageForm } from "./advance-stage-form";
import { StageProgress } from "./stage-progress";
import { StageTimeline } from "./stage-timeline";

interface OriginalStageCardProps {
  original: Original;
  canEdit: boolean;
}

export function OriginalStageCard({
  original,
  canEdit,
}: OriginalStageCardProps): React.JSX.Element {
  const stagesQuery = useStagesQuery(original.id);
  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">Etapa</CardTitle>
        <CardDescription>
          {original.delivered_by
            ? `Entregada por ${original.delivered_by}`
            : "Todavía no se entregó al licitante"}
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <StageProgress current={original.stage} />
        {canEdit && <AdvanceStageForm key={original.stage} original={original} />}
        {stagesQuery.isPending ? (
          <p className="text-sm text-muted-foreground">Cargando…</p>
        ) : stagesQuery.isError ? (
          <p className="text-sm text-destructive">No se pudo cargar el historial.</p>
        ) : (
          <StageTimeline originalId={original.id} events={stagesQuery.data} />
        )}
      </CardContent>
    </Card>
  );
}
