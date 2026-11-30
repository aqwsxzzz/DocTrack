import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import type { Client } from "@/features/clients/types/clients-types";
import {
  FIANZA_STAGES,
  type FianzaStage,
  type OriginalFilters as Filters,
} from "../types/vault-types";

const ALL = "__all__";

interface OriginalsFiltersProps {
  filters: Filters;
  onChange: (filters: Filters) => void;
  clients: Client[] | undefined;
}

export function OriginalsFilters({
  filters,
  onChange,
  clients,
}: OriginalsFiltersProps): React.JSX.Element {
  return (
    <div className="flex flex-wrap items-center gap-2">
      <Select
        value={filters.client_id ?? ALL}
        onValueChange={(v) => onChange({ ...filters, client_id: v === ALL ? null : v })}
      >
        <SelectTrigger className="w-48" aria-label="Cliente">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={ALL}>Todos los clientes</SelectItem>
          {clients?.map((client) => (
            <SelectItem key={client.id} value={client.id}>
              {client.name}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
      <Select
        value={filters.stage ?? ALL}
        onValueChange={(v) =>
          onChange({ ...filters, stage: v === ALL ? null : (v as FianzaStage) })
        }
      >
        <SelectTrigger className="w-56" aria-label="Etapa">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={ALL}>Todas las etapas</SelectItem>
          {FIANZA_STAGES.map((stage) => (
            <SelectItem key={stage} value={stage}>
              {stage}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  );
}
