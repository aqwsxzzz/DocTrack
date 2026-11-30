import { createFileRoute } from "@tanstack/react-router";
import { useState } from "react";
import { toast } from "sonner";
import { Pagination } from "@/components/pagination";
import {
  useInvitesQuery,
  useRevokeInviteMutation,
} from "@/features/invites/api/invites-queries";
import { CreateInviteDialog } from "@/features/invites/components/create-invite-dialog";
import { InvitesTable } from "@/features/invites/components/invites-table";
import type { Invite } from "@/features/invites/types/invites-types";

const PAGE_SIZE = 20;

export const Route = createFileRoute("/_authenticated/admin/invites")({
  component: InvitesPage,
});

function InvitesPage() {
  const [offset, setOffset] = useState(0);
  const query = useInvitesQuery({ limit: PAGE_SIZE, offset });
  const revokeMutation = useRevokeInviteMutation();

  function handleRevoke(invite: Invite): void {
    revokeMutation.mutate(invite.id, {
      onSuccess: () => toast.success("Invitación revocada"),
      onError: () => toast.error("No se pudo revocar la invitación"),
    });
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between gap-4">
        <h1 className="text-2xl font-bold">Invitaciones</h1>
        <CreateInviteDialog />
      </div>
      {query.isPending ? (
        <p className="text-sm text-muted-foreground">Cargando…</p>
      ) : query.isError ? (
        <p className="text-sm text-destructive">
          No se pudieron cargar las invitaciones.
        </p>
      ) : (
        <InvitesTable
          invites={query.data.items}
          onRevoke={handleRevoke}
          pending={revokeMutation.isPending}
        />
      )}
      <Pagination
        offset={offset}
        pageSize={PAGE_SIZE}
        total={query.data?.total ?? 0}
        onChange={setOffset}
      />
    </div>
  );
}
