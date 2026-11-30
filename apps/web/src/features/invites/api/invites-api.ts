import { apiClient } from "@/lib/api-client";
import type {
  Invite,
  InviteCreate,
  InviteCreated,
  InviteListParams,
  InviteListResponse,
  InvitePreview,
} from "../types/invites-types";

export async function listInvites(
  params: InviteListParams,
): Promise<InviteListResponse> {
  const response = await apiClient.get<InviteListResponse>("/invites", {
    params,
  });
  return response.data;
}

export async function createInvite(data: InviteCreate): Promise<InviteCreated> {
  const response = await apiClient.post<InviteCreated>("/invites", data);
  return response.data;
}

export async function revokeInvite(inviteId: string): Promise<Invite> {
  const response = await apiClient.post<Invite>(`/invites/${inviteId}/revoke`);
  return response.data;
}

export async function previewInvite(token: string): Promise<InvitePreview> {
  const response = await apiClient.get<InvitePreview>("/invites/preview", {
    params: { token },
  });
  return response.data;
}
