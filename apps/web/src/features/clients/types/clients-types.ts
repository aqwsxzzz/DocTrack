export type AccessLevel = "read" | "edit";

export interface Client {
  id: string;
  name: string;
  notes: string | null;
  created_at: string;
}

/** A client as seen by the caller, with the caller's level on it. */
export interface ClientWithAccess extends Client {
  access_level: AccessLevel;
}

export interface ClientListResponse {
  items: ClientWithAccess[];
  total: number;
}

export interface ClientCreate {
  name: string;
  notes?: string | null;
}

export interface ClientMember {
  id: string;
  email: string;
  full_name: string;
  access_level: AccessLevel;
  granted_at: string;
}

export interface MemberGrant {
  userId: string;
  accessLevel: AccessLevel;
}

export interface AssignableUser {
  id: string;
  email: string;
  full_name: string;
  role: "admin" | "member";
  created_at: string;
}

export interface ClientListParams {
  limit: number;
  offset: number;
  search: string;
  /** "edit" narrows to clients the caller may edit. */
  access?: AccessLevel;
}
