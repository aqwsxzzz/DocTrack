import type { AccessLevel } from "@/features/clients/types/clients-types";

export type InviteStatus = "pending" | "used" | "expired" | "revoked";

export interface InviteGrant {
  client_id: string;
  client_name: string;
  access_level: AccessLevel;
}

export interface Invite {
  id: string;
  email: string | null;
  label: string | null;
  created_at: string;
  expires_at: string;
  used_at: string | null;
  used_by_name: string | null;
  revoked_at: string | null;
  status: InviteStatus;
  grants: InviteGrant[];
}

export interface InviteListResponse {
  items: Invite[];
  total: number;
}

export interface InviteGrantInput {
  client_id: string;
  access_level: AccessLevel;
}

export interface InviteCreate {
  email: string | null;
  label: string | null;
  expires_in_days: number;
  grants: InviteGrantInput[];
}

/** Returned once at creation — the only time the raw token is visible. */
export interface InviteCreated {
  invite: Invite;
  token: string;
}

export interface InvitePreview {
  email: string | null;
  expires_at: string;
}

export interface InviteListParams {
  limit: number;
  offset: number;
}
