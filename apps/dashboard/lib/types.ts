export type Vertical = "roofing" | "restaurants";

export type PipelineStatus =
  | "NEW"
  | "QUALIFIED"
  | "REVIEWING"
  | "READY_TO_CONTACT"
  | "CONTACTED"
  | "RESPONDED"
  | "CLOSED_WON"
  | "CLOSED_LOST"
  | "DISQUALIFIED";

export type LeadActionType =
  | "APPROVE_FOR_OUTREACH"
  | "REJECT"
  | "REQUEST_MORE_INFO"
  | "MARK_CONTACTED"
  | "MARK_RESPONDED"
  | "ADD_NOTE";

export type CommunicationType = "email" | "sms" | "linkedin" | "call" | "note";
export type CommunicationDirection = "outbound" | "inbound";
export type FollowupStatus = "PENDING" | "COMPLETED" | "CANCELED";
export type FollowupType = "email" | "sms" | "linkedin" | "call" | "note";

export interface UserRef {
  id: string;
  email: string;
  full_name: string;
}

export interface LeadScore {
  id: string;
  score_version: string;
  score_total: number;
  score_grade: string;
  score_breakdown: Record<string, number>;
  llm_explanation: string | null;
  recommended_angle: string | null;
  recommended_outreach: string | null;
  created_at: string;
}

export interface LeadActivity {
  id: string;
  activity_type: string;
  message: string;
  meta: Record<string, unknown> | null;
  created_at: string;
  user_id: string | null;
}

export interface LeadListItem {
  id: string;
  apollo_id: string | null;
  vertical: Vertical;
  company_name: string;
  contact_name: string | null;
  email: string | null;
  phone: string | null;
  city: string | null;
  state: string | null;
  status: PipelineStatus;
  pain_signal_tags: string[];
  score_total: number | null;
  owner_user_id: string | null;
  updated_at: string;
}

export interface LeadDetail {
  id: string;
  apollo_id: string | null;
  vertical: Vertical;
  company_name: string;
  contact_name: string | null;
  email: string | null;
  phone: string | null;
  website: string | null;
  city: string | null;
  state: string | null;
  country: string | null;
  normalized_domain: string | null;
  normalized_phone: string | null;
  employee_count: number | null;
  annual_revenue: number | null;
  pain_signal_tags: string[];
  status: PipelineStatus;
  status_reason: string | null;
  stale_at: string | null;
  owner_user_id: string | null;
  owner: UserRef | null;
  scores: LeadScore[];
  activity: LeadActivity[];
  created_at: string;
  updated_at: string;
}

export interface LeadAction {
  id: string;
  lead_id: string;
  action_type: LeadActionType;
  payload: Record<string, unknown>;
  created_by: string;
  created_at: string;
}

export interface LeadActionResult {
  action: LeadAction;
  status: PipelineStatus;
  stale_at: string | null;
}

export interface LeadCommunication {
  id: string;
  lead_id: string;
  type: CommunicationType;
  direction: CommunicationDirection;
  content: string;
  created_by: string;
  created_at: string;
}

export interface LeadFollowup {
  id: string;
  lead_id: string;
  status: FollowupStatus;
  due_at: string;
  followup_type: FollowupType;
  prompt_text: string;
  created_by: string;
  completed_at: string | null;
  canceled_at: string | null;
  created_at: string;
}

export interface FollowupListItem {
  id: string;
  lead_id: string;
  lead_name: string | null;
  company_name: string;
  owner_user_id: string | null;
  owner_name: string | null;
  followup_type: FollowupType;
  due_at: string;
  status: FollowupStatus;
  prompt_text: string;
  created_by: string;
  completed_at: string | null;
  canceled_at: string | null;
  created_at: string;
}

export interface JobRun {
  id: string;
  job_type: "apollo-import" | "score-leads" | "daily-digest";
  step: string;
  status: "RUNNING" | "SUCCESS" | "FAILED";
  created_at: string;
  details: Record<string, unknown> | null;
}
