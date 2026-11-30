export type TenderType =
  | "Mantenimiento de oferta"
  | "Cumplimiento de contrato"
  | "Cumplimiento de ley"
  | "Otro";

export const TENDER_TYPES: readonly TenderType[] = [
  "Mantenimiento de oferta",
  "Cumplimiento de contrato",
  "Cumplimiento de ley",
  "Otro",
];

/** Lifecycle of a fianza original, in order. It only moves forward. */
export type FianzaStage =
  | "Recibida de la aseguradora"
  | "Entregada al licitante"
  | "Vigente"
  | "Recuperada"
  | "Devuelta a la aseguradora";

export const FIANZA_STAGES: readonly FianzaStage[] = [
  "Recibida de la aseguradora",
  "Entregada al licitante",
  "Vigente",
  "Recuperada",
  "Devuelta a la aseguradora",
];

export const DELIVERY_STAGE: FianzaStage = "Entregada al licitante";

export interface OriginalFilters {
  client_id?: string | null;
  stage?: FianzaStage | null;
}

export interface Original {
  id: string;
  client_id: string;
  client_name: string | null;
  external_owner_id: string | null;
  external_owner_name: string | null;
  tender_type: TenderType;
  tender_number: string;
  contract_expiration_date: string | null;
  description: string;
  stage: FianzaStage;
  stage_changed_at: string | null;
  delivered_by: string | null;
  /** Stage event holding the receipt scan, if one was uploaded. */
  receipt_event_id: string | null;
  has_backup: boolean;
  filename: string | null;
  current_holder: string | null;
  created_by: string;
  created_at: string;
}

export interface OriginalListResponse {
  items: Original[];
  total: number;
}

/** Someone in the real world: an app user, or just a typed name. */
export type PersonSelection = { userId: string } | { label: string };

export interface CreateOriginalInput {
  tender_type: TenderType;
  tender_number: string;
  description: string;
  external_owner_id?: string | null;
  contract_expiration_date?: string | null;
  file?: File | null;
}

export interface CustodyEvent {
  id: string;
  holder_user_id: string | null;
  holder_label: string | null;
  holder_display: string;
  occurred_at: string;
  recorded_by: string;
  recorded_by_name: string | null;
  note: string | null;
  created_at: string;
}

export interface AddCustodyInput {
  holder_user_id?: string | null;
  holder_label?: string | null;
  occurred_at?: string | null;
  note?: string | null;
}

export interface StageEvent {
  id: string;
  stage: FianzaStage;
  performed_by_display: string | null;
  occurred_at: string;
  recorded_by_name: string | null;
  note: string | null;
  filename: string | null;
  created_at: string;
}

export interface AdvanceStageInput {
  stage: FianzaStage;
  /** ISO datetime; omitted = now. */
  occurred_at: string | null;
  performed_by: PersonSelection | null;
  receipt_holder: PersonSelection | null;
  note: string | null;
  file: File | null;
}
