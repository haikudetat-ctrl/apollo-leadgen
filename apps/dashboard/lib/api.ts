import {
  mockFollowups,
  mockJobs,
  mockLeadActionsById,
  mockLeadCommunicationsById,
  mockLeadDetailsById,
  mockLeadFollowupsById,
  mockLeads
} from "@/lib/mock-data";
import type {
  CommunicationDirection,
  CommunicationType,
  FollowupListItem,
  FollowupType,
  JobRun,
  LeadAction,
  LeadActionResult,
  LeadActionType,
  LeadCommunication,
  LeadFollowup,
  LeadDetail,
  LeadListItem
} from "@/lib/types";

const apiBase = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

async function apiRequest<T>(path: string, init?: RequestInit): Promise<T | null> {
  try {
    const res = await fetch(`${apiBase}${path}`, {
      cache: "no-store",
      headers: {
        "Content-Type": "application/json",
        ...(init?.headers ?? {})
      },
      ...init
    });

    if (!res.ok) {
      return null;
    }

    return (await res.json()) as T;
  } catch {
    return null;
  }
}

export async function fetchLeads(): Promise<LeadListItem[]> {
  const payload = await apiRequest<{ items: LeadListItem[] }>("/leads");
  return payload?.items ?? mockLeads;
}

export async function fetchLead(id: string): Promise<LeadDetail | null> {
  const payload = await apiRequest<LeadDetail>(`/leads/${id}`);
  return payload ?? mockLeadDetailsById[id] ?? null;
}

export async function fetchLeadActions(leadId: string): Promise<LeadAction[]> {
  const payload = await apiRequest<LeadAction[]>(`/leads/${leadId}/actions`);
  return payload ?? mockLeadActionsById[leadId] ?? [];
}

export async function fetchLeadCommunications(leadId: string): Promise<LeadCommunication[]> {
  const payload = await apiRequest<LeadCommunication[]>(`/leads/${leadId}/communications`);
  return payload ?? mockLeadCommunicationsById[leadId] ?? [];
}

export async function createLeadAction(
  leadId: string,
  actionType: LeadActionType,
  payload?: Record<string, unknown>
): Promise<LeadActionResult | null> {
  return apiRequest<LeadActionResult>(`/leads/${leadId}/action`, {
    method: "POST",
    body: JSON.stringify({ action_type: actionType, payload: payload ?? {} })
  });
}

export async function createLeadCommunication(
  leadId: string,
  communicationType: CommunicationType,
  direction: CommunicationDirection,
  content: string
): Promise<LeadCommunication | null> {
  return apiRequest<LeadCommunication>(`/leads/${leadId}/communication`, {
    method: "POST",
    body: JSON.stringify({ type: communicationType, direction, content })
  });
}

export async function fetchLeadFollowups(leadId: string): Promise<LeadFollowup[]> {
  const payload = await apiRequest<LeadFollowup[]>(`/leads/${leadId}/followups`);
  return payload ?? mockLeadFollowupsById[leadId] ?? [];
}

export async function createLeadFollowup(
  leadId: string,
  dueAt: string,
  followupType: FollowupType,
  promptText: string
): Promise<LeadFollowup | null> {
  return apiRequest<LeadFollowup>(`/leads/${leadId}/followups`, {
    method: "POST",
    body: JSON.stringify({ due_at: dueAt, followup_type: followupType, prompt_text: promptText })
  });
}

export async function completeFollowup(followupId: string): Promise<LeadFollowup | null> {
  return apiRequest<LeadFollowup>(`/followups/${followupId}/complete`, { method: "POST" });
}

export async function cancelFollowup(followupId: string): Promise<LeadFollowup | null> {
  return apiRequest<LeadFollowup>(`/followups/${followupId}/cancel`, { method: "POST" });
}

export async function fetchFollowups(): Promise<FollowupListItem[]> {
  const payload = await apiRequest<FollowupListItem[]>("/followups");
  return payload ?? mockFollowups;
}

export async function fetchJobs(): Promise<JobRun[]> {
  const payload = await apiRequest<JobRun[]>("/jobs");
  return payload ?? mockJobs;
}
