import {
  useMutation,
  useQuery,
  useQueryClient,
  type UseMutationResult,
  type UseQueryResult,
} from "@tanstack/react-query";
import {
  createInvite,
  listInvites,
  previewInvite,
  revokeInvite,
} from "./invites-api";
import type {
  Invite,
  InviteCreate,
  InviteCreated,
  InviteListParams,
  InviteListResponse,
  InvitePreview,
} from "../types/invites-types";

export const inviteKeys = {
  all: ["invites"] as const,
  list: (params: InviteListParams) => ["invites", "list", params] as const,
  preview: (token: string) => ["invites", "preview", token] as const,
};

export function useInvitesQuery(
  params: InviteListParams,
): UseQueryResult<InviteListResponse, Error> {
  return useQuery({
    queryKey: inviteKeys.list(params),
    queryFn: () => listInvites(params),
  });
}

export function useInvitePreviewQuery(
  token: string,
): UseQueryResult<InvitePreview, Error> {
  return useQuery({
    queryKey: inviteKeys.preview(token),
    queryFn: () => previewInvite(token),
    enabled: Boolean(token),
    retry: false,
  });
}

export function useCreateInviteMutation(): UseMutationResult<
  InviteCreated,
  Error,
  InviteCreate
> {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: createInvite,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: inviteKeys.all }),
  });
}

export function useRevokeInviteMutation(): UseMutationResult<
  Invite,
  Error,
  string
> {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: revokeInvite,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: inviteKeys.all }),
  });
}
