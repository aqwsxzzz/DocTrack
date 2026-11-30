import { useState } from "react";
import { toast } from "sonner";
import { SectionTabs } from "@/components/section-tabs";
import { useAuthStore } from "@/features/auth/store/auth-store";
import {
  useClientsQuery,
  useEditableClientsQuery,
} from "@/features/clients/api/clients-queries";
import {
  useAllOriginalsQuery,
  useDeleteOriginalMutation,
} from "../api/vault-queries";
import type { Original, OriginalFilters } from "../types/vault-types";
import { CreateOriginalDialog } from "./create-original-dialog";
import { OriginalsFilters } from "./originals-filters";
import { OriginalsTable } from "./originals-table";

export function OriginalsBrowser(): React.JSX.Element {
  const isAdmin = useAuthStore((state) => state.user?.role === "admin");
  const [filters, setFilters] = useState<OriginalFilters>({});
  const query = useAllOriginalsQuery(filters);
  const deleteMutation = useDeleteOriginalMutation();
  const clientsQuery = useClientsQuery({ limit: 100, offset: 0, search: "" });
  const canCreate = (useEditableClientsQuery().data?.items.length ?? 0) > 0;

  function handleDelete(original: Original): void {
    deleteMutation.mutate(original.id, {
      onSuccess: () => toast.success("Original eliminado"),
      onError: () => toast.error("No se pudo eliminar el original"),
    });
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <SectionTabs />
        {canCreate && <CreateOriginalDialog />}
      </div>
      <OriginalsFilters
        filters={filters}
        onChange={setFilters}
        clients={clientsQuery.data?.items}
      />
      {query.isPending ? (
        <p className="text-sm text-muted-foreground">Cargando…</p>
      ) : query.isError ? (
        <p className="text-sm text-destructive">
          No se pudieron cargar los originales.
        </p>
      ) : (
        <OriginalsTable
          originals={query.data.items}
          showClient
          onDelete={isAdmin ? handleDelete : undefined}
        />
      )}
    </div>
  );
}
