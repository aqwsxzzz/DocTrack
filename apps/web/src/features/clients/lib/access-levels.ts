import type { AccessLevel } from "../types/clients-types";

export const ACCESS_LEVELS: readonly AccessLevel[] = ["read", "edit"];

export const ACCESS_LEVEL_LABELS: Record<AccessLevel, string> = {
  read: "Solo lectura",
  edit: "Edición",
};

export function isAccessLevel(value: string): value is AccessLevel {
  return (ACCESS_LEVELS as readonly string[]).includes(value);
}
