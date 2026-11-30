import { useState } from "react";
import { isAxiosError } from "axios";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { useAdvanceStageMutation } from "../api/vault-queries";
import {
  DELIVERY_STAGE,
  FIANZA_STAGES,
  type FianzaStage,
  type Original,
  type PersonSelection,
} from "../types/vault-types";
import { PersonField } from "./person-field";

function nextStages(current: FianzaStage): FianzaStage[] {
  return FIANZA_STAGES.slice(FIANZA_STAGES.indexOf(current) + 1);
}

function errorMessage(error: Error): string {
  const detail: unknown = isAxiosError(error) ? error.response?.data?.detail : null;
  return typeof detail === "string" ? detail : "No se pudo cambiar la etapa";
}

/** Move the original forward. Delivery asks who delivered and takes the receipt scan. */
export function AdvanceStageForm({
  original,
}: {
  original: Original;
}): React.JSX.Element | null {
  const options = nextStages(original.stage);
  const [stage, setStage] = useState<FianzaStage | undefined>(options[0]);
  const [date, setDate] = useState("");
  const [performedBy, setPerformedBy] = useState<PersonSelection | null>(null);
  const [receiptHolder, setReceiptHolder] = useState<PersonSelection | null>(null);
  const [note, setNote] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const mutation = useAdvanceStageMutation(original.id);

  if (stage === undefined) {
    return null;
  }
  const isDelivery = stage === DELIVERY_STAGE;

  function handleSubmit(target: FianzaStage): void {
    if (target === DELIVERY_STAGE && performedBy === null) {
      toast.error("Indicá quién entregó la fianza");
      return;
    }
    mutation.mutate(
      {
        stage: target,
        occurred_at: date ? new Date(`${date}T12:00:00`).toISOString() : null,
        performed_by: performedBy,
        receipt_holder: target === DELIVERY_STAGE ? receiptHolder : null,
        note: note.trim() || null,
        file,
      },
      {
        onSuccess: () => toast.success(`Etapa: ${target}`),
        onError: (error) => toast.error(errorMessage(error)),
      },
    );
  }

  return (
    <div className="space-y-3 rounded-md border p-4">
      <div className="grid gap-3 sm:grid-cols-2">
        <div className="space-y-2">
          <Label>Nueva etapa</Label>
          <Select value={stage} onValueChange={(v) => setStage(v as FianzaStage)}>
            <SelectTrigger>
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              {options.map((option) => (
                <SelectItem key={option} value={option}>
                  {option}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
        <div className="space-y-2">
          <Label htmlFor="stage-date">Fecha (vacío = hoy)</Label>
          <Input
            id="stage-date"
            type="date"
            value={date}
            onChange={(event) => setDate(event.target.value)}
          />
        </div>
      </div>
      <PersonField
        key={`by-${stage}`}
        label={isDelivery ? "Entregada por" : "Realizado por"}
        noneLabel={isDelivery ? undefined : "Sin indicar"}
        onChange={setPerformedBy}
      />
      {isDelivery && (
        <PersonField
          label="Guarda el recibo"
          noneLabel="La misma persona que entregó"
          onChange={setReceiptHolder}
        />
      )}
      <div className="space-y-2">
        <Label htmlFor="stage-file">
          {isDelivery ? "Recibo de entrega (escaneo)" : "Archivo (opcional)"}
        </Label>
        <Input
          id="stage-file"
          type="file"
          onChange={(event) => setFile(event.target.files?.[0] ?? null)}
        />
      </div>
      <Input
        placeholder="Nota (opcional)"
        value={note}
        onChange={(event) => setNote(event.target.value)}
      />
      <Button onClick={() => handleSubmit(stage)} disabled={mutation.isPending}>
        {mutation.isPending ? "Guardando…" : "Avanzar etapa"}
      </Button>
    </div>
  );
}
