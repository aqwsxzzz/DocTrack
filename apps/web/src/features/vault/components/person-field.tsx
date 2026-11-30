import { useState } from "react";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { usePersonCandidates } from "../hooks/use-person-candidates";
import type { PersonSelection } from "../types/vault-types";

type PersonMode = "none" | "label" | "user";

interface PersonFieldProps {
  label: string;
  onChange: (value: PersonSelection | null) => void;
  /** Text for the "nobody" option; omit to make the field required. */
  noneLabel?: string;
  placeholder?: string;
}

/** Pick an app user or type a name (e.g. a contractor employee without an account). */
export function PersonField({
  label,
  onChange,
  noneLabel,
  placeholder = "Nombre y empresa",
}: PersonFieldProps): React.JSX.Element {
  const [mode, setMode] = useState<PersonMode>(noneLabel ? "none" : "label");
  const [text, setText] = useState("");
  const [userId, setUserId] = useState("");
  const candidates = usePersonCandidates(mode === "user");

  function changeMode(next: string): void {
    setMode(next as PersonMode);
    setText("");
    setUserId("");
    onChange(null);
  }
  function changeText(value: string): void {
    setText(value);
    onChange(value.trim() ? { label: value.trim() } : null);
  }
  function changeUser(value: string): void {
    setUserId(value);
    onChange(value ? { userId: value } : null);
  }

  return (
    <div className="space-y-2">
      <Label>{label}</Label>
      <Select value={mode} onValueChange={changeMode}>
        <SelectTrigger>
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          {noneLabel && <SelectItem value="none">{noneLabel}</SelectItem>}
          <SelectItem value="label">Escribir nombre</SelectItem>
          <SelectItem value="user">Usuario de la app</SelectItem>
        </SelectContent>
      </Select>
      {mode === "label" && (
        <Input
          placeholder={placeholder}
          value={text}
          onChange={(event) => changeText(event.target.value)}
        />
      )}
      {mode === "user" && (
        <Select value={userId} onValueChange={changeUser}>
          <SelectTrigger>
            <SelectValue placeholder="Elegí un usuario" />
          </SelectTrigger>
          <SelectContent>
            {candidates.map((candidate) => (
              <SelectItem key={candidate.id} value={candidate.id}>
                {candidate.full_name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      )}
    </div>
  );
}
