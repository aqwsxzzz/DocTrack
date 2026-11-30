import { apiClient } from "@/lib/api-client";
import type {
  AssignableUser,
  Client,
  ClientWithAccess,
  ClientCreate,
  ClientListParams,
  ClientListResponse,
  ClientMember,
  MemberGrant,
} from "../types/clients-types";

export async function listClients(
  params: ClientListParams,
): Promise<ClientListResponse> {
  const response = await apiClient.get<ClientListResponse>("/clients", {
    params: {
      limit: params.limit,
      offset: params.offset,
      search: params.search || undefined,
      access: params.access,
    },
  });
  return response.data;
}

export async function createClient(data: ClientCreate): Promise<Client> {
  const response = await apiClient.post<Client>("/clients", data);
  return response.data;
}

export async function getClient(clientId: string): Promise<ClientWithAccess> {
  const response = await apiClient.get<ClientWithAccess>(`/clients/${clientId}`);
  return response.data;
}

export async function deleteClient(clientId: string): Promise<void> {
  await apiClient.delete(`/clients/${clientId}`);
}

export async function listMembers(clientId: string): Promise<ClientMember[]> {
  const response = await apiClient.get<ClientMember[]>(
    `/clients/${clientId}/members`,
  );
  return response.data;
}

export async function addMember(
  clientId: string,
  grant: MemberGrant,
): Promise<ClientMember[]> {
  const response = await apiClient.post<ClientMember[]>(
    `/clients/${clientId}/members`,
    { user_id: grant.userId, access_level: grant.accessLevel },
  );
  return response.data;
}

export async function updateMemberLevel(
  clientId: string,
  grant: MemberGrant,
): Promise<ClientMember[]> {
  const response = await apiClient.patch<ClientMember[]>(
    `/clients/${clientId}/members/${grant.userId}`,
    { access_level: grant.accessLevel },
  );
  return response.data;
}

export async function removeMember(
  clientId: string,
  userId: string,
): Promise<void> {
  await apiClient.delete(`/clients/${clientId}/members/${userId}`);
}

export async function listUsers(): Promise<AssignableUser[]> {
  const response = await apiClient.get<AssignableUser[]>("/auth/users");
  return response.data;
}
