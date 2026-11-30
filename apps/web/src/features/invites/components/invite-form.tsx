import { useState } from "react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { DialogFooter } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { useCreateInviteMutation } from "../api/invites-queries";
import type { InviteCreated, InviteGrantInput } from "../types/invites-types";
import { InviteGrantsEditor } from "./invite-grants-editor";

const EXPIRY_OPTIONS = ["1", "3", "7", "14", "30"] as const;
const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function InviteForm({
  onCreated,
}: {
  onCreated: (created: InviteCreated) => void;
}): React.JSX.Element {
  const [label, setLabel] = useState("");
  const [email, setEmail] = useState("");
  const [expiryDays, setExpiryDays] = useState("7");
  const [grants, setGrants] = useState<InviteGrantInput[]>([]);
  const mutation = useCreateInviteMutation();

  function handleSubmit(): void {
    const trimmedEmail = email.trim();
    if (trimmedEmail && !EMAIL_PATTERN.test(trimmedEmail)) {
      toast.error("Correo electrónico inválido");
      return;
    }
    mutation.mutate(
      {
        label: label.trim() || null,
        email: trimmedEmail || null,
        expires_in_days: Number(expiryDays),
        grants,
      },
      {
        onSuccess: onCreated,
        onError: () => toast.error("No se pudo crear la invitación"),
      },
    );
  }

  return (
    <>
      <div className="space-y-4">
        <div className="space-y-2">
          <Label htmlFor="invite-label">Para quién (nota interna)</Label>
          <Input
            id="invite-label"
            placeholder="Ej.: Juan — Constructora X"
            value={label}
            onChange={(event) => setLabel(event.target.value)}
          />
        </div>
        <div className="space-y-2">
          <Label htmlFor="invite-email">Correo (opcional)</Label>
          <Input
            id="invite-email"
            type="email"
            placeholder="Si lo completás, solo ese correo puede usarla"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
          />
        </div>
        <div className="space-y-2">
          <Label>Vence en</Label>
          <Select value={expiryDays} onValueChange={setExpiryDays}>
            <SelectTrigger className="w-40">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              {EXPIRY_OPTIONS.map((days) => (
                <SelectItem key={days} value={days}>
                  {days === "1" ? "1 día" : `${days} días`}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
        <InviteGrantsEditor value={grants} onChange={setGrants} />
      </div>
      <DialogFooter>
        <Button onClick={handleSubmit} disabled={mutation.isPending}>
          {mutation.isPending ? "Creando…" : "Crear invitación"}
        </Button>
      </DialogFooter>
    </>
  );
}
