import { ACCESS_LEVEL_LABELS } from "@/features/clients/lib/access-levels";
import type { Invite, InviteStatus } from "../types/invites-types";

export const INVITE_STATUS_LABELS: Record<InviteStatus, string> = {
  pending: "Pendiente",
  used: "Usada",
  expired: "Vencida",
  revoked: "Revocada",
};

export function buildInviteLink(token: string): string {
  const url = new URL("/register", window.location.origin);
  url.searchParams.set("token", token);
  return url.toString();
}

export function inviteRecipient(invite: Invite): string {
  return [invite.label, invite.email].filter(Boolean).join(" · ") || "—";
}

export function inviteGrantsSummary(invite: Invite): string {
  if (invite.grants.length === 0) {
    return "Sin clientes";
  }
  return invite.grants
    .map((g) => `${g.client_name} (${ACCESS_LEVEL_LABELS[g.access_level]})`)
    .join(", ");
}
