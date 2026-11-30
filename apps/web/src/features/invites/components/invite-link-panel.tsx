import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { formatDate } from "@/lib/format";
import type { InviteCreated } from "../types/invites-types";
import { buildInviteLink } from "../lib/invite-format";

/** Shows the freshly created link — the token can't be recovered later. */
export function InviteLinkPanel({
  created,
}: {
  created: InviteCreated;
}): React.JSX.Element {
  const link = buildInviteLink(created.token);

  async function handleCopy(): Promise<void> {
    try {
      await navigator.clipboard.writeText(link);
      toast.success("Enlace copiado");
    } catch {
      toast.error("No se pudo copiar. Seleccioná el enlace y copialo a mano");
    }
  }

  return (
    <div className="space-y-3">
      <p className="text-sm">
        Enviá este enlace a la persona invitada. Sirve una sola vez y vence el{" "}
        {formatDate(created.invite.expires_at)}.
      </p>
      <div className="flex items-center gap-2">
        <Input
          readOnly
          value={link}
          aria-label="Enlace de invitación"
          onFocus={(event) => event.target.select()}
        />
        <Button onClick={handleCopy}>Copiar</Button>
      </div>
      <p className="text-sm text-muted-foreground">
        Guardalo ahora: por seguridad no se puede volver a mostrar.
      </p>
    </div>
  );
}
