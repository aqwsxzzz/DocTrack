import { isAxiosError } from "axios";

/** The server's "too many attempts" message when the request was rate limited. */
export function rateLimitMessage(error: unknown): string | null {
  if (!isAxiosError(error) || error.response?.status !== 429) {
    return null;
  }
  const detail: unknown = error.response.data?.detail;
  return typeof detail === "string"
    ? detail
    : "Demasiados intentos. Probá de nuevo en unos minutos.";
}
