import { Button } from "@/components/ui/button";
import type { AccessLevel, ClientMember } from "../types/clients-types";
import { AccessLevelSelect } from "./access-level-select";

interface MembersListProps {
  members: ClientMember[];
  onRemove: (userId: string) => void;
  onLevelChange: (userId: string, level: AccessLevel) => void;
  pending: boolean;
}

export function MembersList({
  members,
  onRemove,
  onLevelChange,
  pending,
}: MembersListProps): React.JSX.Element {
  if (members.length === 0) {
    return <p className="text-sm text-muted-foreground">Sin miembros asignados.</p>;
  }
  return (
    <ul className="divide-y rounded-md border">
      {members.map((member) => (
        <li
          key={member.id}
          className="flex items-center justify-between gap-4 px-4 py-2"
        >
          <div>
            <p className="font-medium">{member.full_name}</p>
            <p className="text-sm text-muted-foreground">{member.email}</p>
          </div>
          <div className="flex items-center gap-2">
            <AccessLevelSelect
              value={member.access_level}
              onChange={(level) => onLevelChange(member.id, level)}
              disabled={pending}
            />
            <Button
              variant="outline"
              size="sm"
              disabled={pending}
              onClick={() => onRemove(member.id)}
            >
              Quitar
            </Button>
          </div>
        </li>
      ))}
    </ul>
  );
}
