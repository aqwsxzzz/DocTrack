import { useQuery } from "@tanstack/react-query";
import { listUsers } from "@/features/clients/api/clients-api";
import { useAuthStore } from "@/features/auth/store/auth-store";

export interface PersonCandidate {
  id: string;
  full_name: string;
}

/** App users who can be picked: everyone for admins, only themselves for members. */
export function usePersonCandidates(enabled: boolean): PersonCandidate[] {
  const user = useAuthStore((state) => state.user);
  const isAdmin = user?.role === "admin";
  const usersQuery = useQuery({
    queryKey: ["users"],
    queryFn: listUsers,
    enabled: isAdmin && enabled,
  });
  if (isAdmin) {
    return usersQuery.data ?? [];
  }
  return user ? [{ id: user.id, full_name: user.full_name }] : [];
}
