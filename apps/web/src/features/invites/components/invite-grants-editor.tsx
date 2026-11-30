import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { useClientsQuery } from "@/features/clients/api/clients-queries";
import { AccessLevelSelect } from "@/features/clients/components/access-level-select";
import type { AccessLevel } from "@/features/clients/types/clients-types";
import type { InviteGrantInput } from "../types/invites-types";

interface InviteGrantsEditorProps {
  value: InviteGrantInput[];
  onChange: (grants: InviteGrantInput[]) => void;
}

/** Pick the clients (and level on each) the invitee gets on sign-up. */
export function InviteGrantsEditor({
  value,
  onChange,
}: InviteGrantsEditorProps): React.JSX.Element {
  const [clientId, setClientId] = useState("");
  const [level, setLevel] = useState<AccessLevel>("read");
  const clientsQuery = useClientsQuery({ limit: 100, offset: 0, search: "" });
  const clients = clientsQuery.data?.items ?? [];
  const chosen = new Set(value.map((g) => g.client_id));
  const names = new Map(clients.map((c) => [c.id, c.name]));

  function handleAdd(): void {
    if (!clientId) {
      return;
    }
    onChange([...value, { client_id: clientId, access_level: level }]);
    setClientId("");
  }

  function setGrantLevel(id: string, accessLevel: AccessLevel): void {
    onChange(
      value.map((g) => (g.client_id === id ? { ...g, access_level: accessLevel } : g)),
    );
  }

  return (
    <div className="space-y-2">
      <Label>Clientes y permisos</Label>
      <div className="flex items-center gap-2">
        <Select value={clientId} onValueChange={setClientId}>
          <SelectTrigger className="flex-1">
            <SelectValue placeholder="Elegí un cliente" />
          </SelectTrigger>
          <SelectContent>
            {clients
              .filter((c) => !chosen.has(c.id))
              .map((c) => (
                <SelectItem key={c.id} value={c.id}>
                  {c.name}
                </SelectItem>
              ))}
          </SelectContent>
        </Select>
        <AccessLevelSelect value={level} onChange={setLevel} />
        <Button variant="outline" onClick={handleAdd} disabled={!clientId}>
          Agregar
        </Button>
      </div>
      <GrantsList
        grants={value}
        names={names}
        onLevelChange={setGrantLevel}
        onRemove={(id) => onChange(value.filter((g) => g.client_id !== id))}
      />
    </div>
  );
}

interface GrantsListProps {
  grants: InviteGrantInput[];
  names: Map<string, string>;
  onLevelChange: (clientId: string, level: AccessLevel) => void;
  onRemove: (clientId: string) => void;
}

function GrantsList({
  grants,
  names,
  onLevelChange,
  onRemove,
}: GrantsListProps): React.JSX.Element {
  if (grants.length === 0) {
    return (
      <p className="text-sm text-muted-foreground">
        Sin clientes: el usuario no verá nada hasta que le asignes alguno.
      </p>
    );
  }
  return (
    <ul className="divide-y rounded-md border">
      {grants.map((grant) => (
        <li
          key={grant.client_id}
          className="flex items-center justify-between gap-2 px-3 py-2"
        >
          <span className="text-sm font-medium">
            {names.get(grant.client_id) ?? "—"}
          </span>
          <div className="flex items-center gap-2">
            <AccessLevelSelect
              value={grant.access_level}
              onChange={(lvl) => onLevelChange(grant.client_id, lvl)}
            />
            <Button variant="outline" size="sm" onClick={() => onRemove(grant.client_id)}>
              Quitar
            </Button>
          </div>
        </li>
      ))}
    </ul>
  );
}
