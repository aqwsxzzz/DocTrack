import { Button } from "@/components/ui/button";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { formatDate } from "@/lib/format";
import {
  INVITE_STATUS_LABELS,
  inviteGrantsSummary,
  inviteRecipient,
} from "../lib/invite-format";
import type { Invite } from "../types/invites-types";

interface InvitesTableProps {
  invites: Invite[];
  onRevoke: (invite: Invite) => void;
  pending: boolean;
}

export function InvitesTable({
  invites,
  onRevoke,
  pending,
}: InvitesTableProps): React.JSX.Element {
  if (invites.length === 0) {
    return <p className="text-sm text-muted-foreground">No hay invitaciones.</p>;
  }
  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Para</TableHead>
          <TableHead>Clientes</TableHead>
          <TableHead>Estado</TableHead>
          <TableHead>Vence</TableHead>
          <TableHead className="text-right">Acciones</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {invites.map((invite) => (
          <TableRow key={invite.id}>
            <TableCell className="font-medium">{inviteRecipient(invite)}</TableCell>
            <TableCell className="text-muted-foreground">
              {inviteGrantsSummary(invite)}
            </TableCell>
            <TableCell>
              <InviteStatusText invite={invite} />
            </TableCell>
            <TableCell>{formatDate(invite.expires_at)}</TableCell>
            <TableCell className="text-right">
              {invite.status === "pending" && (
                <Button
                  variant="outline"
                  size="sm"
                  disabled={pending}
                  onClick={() => onRevoke(invite)}
                >
                  Revocar
                </Button>
              )}
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}

function InviteStatusText({ invite }: { invite: Invite }): React.JSX.Element {
  const label = INVITE_STATUS_LABELS[invite.status];
  if (invite.status === "used" && invite.used_by_name) {
    return <span>{`${label} por ${invite.used_by_name}`}</span>;
  }
  return <span>{label}</span>;
}
