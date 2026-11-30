import { useState } from "react";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import type { InviteCreated } from "../types/invites-types";
import { InviteForm } from "./invite-form";
import { InviteLinkPanel } from "./invite-link-panel";

export function CreateInviteDialog(): React.JSX.Element {
  const [open, setOpen] = useState(false);
  const [created, setCreated] = useState<InviteCreated | null>(null);

  function handleOpenChange(next: boolean): void {
    setOpen(next);
    if (!next) {
      setCreated(null);
    }
  }

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogTrigger asChild>
        <Button>Nueva invitación</Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>
            {created ? "Invitación creada" : "Nueva invitación"}
          </DialogTitle>
          <DialogDescription>
            {created
              ? "El enlace crea una cuenta con los clientes y permisos elegidos."
              : "Elegí a qué clientes accede la persona y con qué permiso."}
          </DialogDescription>
        </DialogHeader>
        {created ? (
          <InviteLinkPanel created={created} />
        ) : (
          <InviteForm onCreated={setCreated} />
        )}
      </DialogContent>
    </Dialog>
  );
}
