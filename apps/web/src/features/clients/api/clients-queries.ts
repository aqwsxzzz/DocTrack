import {
  useMutation,
  useQuery,
  useQueryClient,
  type UseMutationResult,
  type UseQueryResult,
} from "@tanstack/react-query";
import {
  addMember,
  createClient,
  deleteClient,
  getClient,
  listClients,
  listMembers,
  listUsers,
  removeMember,
  updateMemberLevel,
} from "./clients-api";
import type {
  AssignableUser,
  Client,
  ClientCreate,
  ClientListParams,
  ClientListResponse,
  ClientMember,
  ClientWithAccess,
  MemberGrant,
} from "../types/clients-types";

export const clientKeys = {
  all: ["clients"] as const,
  list: (params: ClientListParams) => ["clients", "list", params] as const,
  detail: (id: string) => ["clients", "detail", id] as const,
  members: (id: string) => ["clients", id, "members"] as const,
  users: ["users"] as const,
};

export function useClientsQuery(
  params: ClientListParams,
): UseQueryResult<ClientListResponse, Error> {
  return useQuery({
    queryKey: clientKeys.list(params),
    queryFn: () => listClients(params),
  });
}

export function useClientQuery(
  id: string,
): UseQueryResult<ClientWithAccess, Error> {
  return useQuery({
    queryKey: clientKeys.detail(id),
    queryFn: () => getClient(id),
    enabled: Boolean(id),
  });
}

/** Clients the caller may create/edit records for (pickers, create buttons). */
export function useEditableClientsQuery(): UseQueryResult<
  ClientListResponse,
  Error
> {
  return useClientsQuery({ limit: 100, offset: 0, search: "", access: "edit" });
}

/** True once the caller is known to have `edit` on this client ("" = not yet known). */
export function useCanEditClient(clientId: string): boolean {
  return useClientQuery(clientId).data?.access_level === "edit";
}

export function useUsersQuery(): UseQueryResult<AssignableUser[], Error> {
  return useQuery({ queryKey: clientKeys.users, queryFn: listUsers });
}

export function useMembersQuery(
  clientId: string,
): UseQueryResult<ClientMember[], Error> {
  return useQuery({
    queryKey: clientKeys.members(clientId),
    queryFn: () => listMembers(clientId),
  });
}

export function useCreateClientMutation(): UseMutationResult<
  Client,
  Error,
  ClientCreate
> {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: createClient,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: clientKeys.all }),
  });
}

export function useDeleteClientMutation(): UseMutationResult<void, Error, string> {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: deleteClient,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: clientKeys.all }),
  });
}

export function useAddMemberMutation(
  clientId: string,
): UseMutationResult<ClientMember[], Error, MemberGrant> {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (grant: MemberGrant) => addMember(clientId, grant),
    onSuccess: (members) =>
      queryClient.setQueryData(clientKeys.members(clientId), members),
  });
}

export function useUpdateMemberLevelMutation(
  clientId: string,
): UseMutationResult<ClientMember[], Error, MemberGrant> {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (grant: MemberGrant) => updateMemberLevel(clientId, grant),
    onSuccess: (members) =>
      queryClient.setQueryData(clientKeys.members(clientId), members),
  });
}

export function useRemoveMemberMutation(
  clientId: string,
): UseMutationResult<void, Error, string> {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (userId: string) => removeMember(clientId, userId),
    onSuccess: () =>
      queryClient.invalidateQueries({ queryKey: clientKeys.members(clientId) }),
  });
}
