import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  ACCESS_LEVEL_LABELS,
  ACCESS_LEVELS,
  isAccessLevel,
} from "../lib/access-levels";
import type { AccessLevel } from "../types/clients-types";

interface AccessLevelSelectProps {
  value: AccessLevel;
  onChange: (level: AccessLevel) => void;
  disabled?: boolean;
}

export function AccessLevelSelect({
  value,
  onChange,
  disabled,
}: AccessLevelSelectProps): React.JSX.Element {
  function handleChange(next: string): void {
    if (isAccessLevel(next)) {
      onChange(next);
    }
  }

  return (
    <Select value={value} onValueChange={handleChange} disabled={disabled}>
      <SelectTrigger className="w-36" aria-label="Nivel de acceso">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        {ACCESS_LEVELS.map((level) => (
          <SelectItem key={level} value={level}>
            {ACCESS_LEVEL_LABELS[level]}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  );
}
