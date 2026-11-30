import { useState } from "react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useAddCustodyMutation } from "../api/vault-queries";
import type { PersonSelection } from "../types/vault-types";
import { PersonField } from "./person-field";

/** Record that the receipt changed hands (the exception, not the norm). */
export function AddCustodyForm({
  originalId,
}: {
  originalId: string;
}): React.JSX.Element {
  const [holder, setHolder] = useState<PersonSelection | null>(null);
  const [note, setNote] = useState("");
  const [formKey, setFormKey] = useState(0);
  const mutation = useAddCustodyMutation(originalId);

  function handleSubmit(): void {
    if (holder === null) {
      toast.error("Indicá quién tiene el recibo");
      return;
    }
    const target =
      "userId" in holder
        ? { holder_user_id: holder.userId }
        : { holder_label: holder.label };
    mutation.mutate(
      { ...target, note: note.trim() || null },
      {
        onSuccess: () => {
          toast.success("Cambio de tenedor registrado");
          setHolder(null);
          setNote("");
          setFormKey((key) => key + 1);
        },
        onError: () => toast.error("No se pudo registrar el cambio"),
      },
    );
  }

  return (
    <div className="space-y-3 rounded-md border p-4">
      <PersonField
        key={formKey}
        label="El recibo pasó a manos de"
        onChange={setHolder}
      />
      <Input
        placeholder="Nota (opcional)"
        value={note}
        onChange={(event) => setNote(event.target.value)}
      />
      <Button onClick={handleSubmit} disabled={mutation.isPending}>
        {mutation.isPending ? "Registrando…" : "Registrar cambio"}
      </Button>
    </div>
  );
}
