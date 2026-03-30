import type {
  FollowupListItem,
  JobRun,
  LeadAction,
  LeadCommunication,
  LeadDetail,
  LeadFollowup,
  LeadListItem,
  PipelineStatus
} from "@/lib/types";

export const pipelineOrder: PipelineStatus[] = [
  "NEW",
  "QUALIFIED",
  "REVIEWING",
  "READY_TO_CONTACT",
  "CONTACTED",
  "RESPONDED",
  "CLOSED_WON",
  "CLOSED_LOST",
  "DISQUALIFIED"
];

export const mockLeads: LeadListItem[] = [
  {
    id: "1",
    apollo_id: "ap_roof_110",
    vertical: "roofing",
    company_name: "Northside Roof Works",
    contact_name: "Elliot Park",
    email: "elliot@northsideroof.com",
    phone: "(617) 555-0144",
    city: "Boston",
    state: "MA",
    status: "QUALIFIED",
    pain_signal_tags: ["small_field_team"],
    score_total: 82,
    owner_user_id: "u1",
    updated_at: "2026-03-30T09:05:00Z"
  },
  {
    id: "2",
    apollo_id: "ap_roof_111",
    vertical: "roofing",
    company_name: "Summit Shield Roofing",
    contact_name: "Avery Long",
    email: "avery@gmail.com",
    phone: "(303) 555-0191",
    city: "Denver",
    state: "CO",
    status: "NEW",
    pain_signal_tags: ["no_website"],
    score_total: 63,
    owner_user_id: "u2",
    updated_at: "2026-03-30T08:45:00Z"
  },
  {
    id: "3",
    apollo_id: "ap_rest_210",
    vertical: "restaurants",
    company_name: "Luma Table Group",
    contact_name: "Sofia Reed",
    email: "sofia@lumatablegroup.com",
    phone: "(212) 555-0148",
    city: "New York",
    state: "NY",
    status: "READY_TO_CONTACT",
    pain_signal_tags: ["high_ops_complexity"],
    score_total: 91,
    owner_user_id: "u1",
    updated_at: "2026-03-30T08:20:00Z"
  },
  {
    id: "4",
    apollo_id: "ap_rest_213",
    vertical: "restaurants",
    company_name: "Elm Street Eatery",
    contact_name: "Noah Quinn",
    email: "noah@elmstreeteatery.com",
    phone: null,
    city: "Phoenix",
    state: "AZ",
    status: "REVIEWING",
    pain_signal_tags: ["no_website", "missing_phone"],
    score_total: 69,
    owner_user_id: "u2",
    updated_at: "2026-03-30T08:10:00Z"
  }
];

export const mockLeadDetailsById: Record<string, LeadDetail> = {
  "1": {
    id: "1",
    apollo_id: "ap_roof_110",
    vertical: "roofing",
    company_name: "Northside Roof Works",
    contact_name: "Elliot Park",
    email: "elliot@northsideroof.com",
    phone: "(617) 555-0144",
    website: "https://northsideroof.com",
    city: "Boston",
    state: "MA",
    country: "US",
    normalized_domain: "northsideroof.com",
    normalized_phone: "6175550144",
    employee_count: 18,
    annual_revenue: 2900000,
    pain_signal_tags: ["small_field_team"],
    status: "QUALIFIED",
    status_reason: "Seeded status",
    stale_at: null,
    owner_user_id: "u1",
    owner: { id: "u1", email: "owner@leadgen.internal", full_name: "Taylor Owner" },
    scores: [
      {
        id: "s1",
        score_version: "v1",
        score_total: 82,
        score_grade: "B",
        score_breakdown: { segment_fit: 25, revenue_fit: 17, contactability: 25, digital_presence: 15, geo_fit: 10 },
        llm_explanation: "Northside Roof Works scored well on fit, contactability, and market presence.",
        recommended_angle: "Position around faster quote-to-close workflow and fewer missed inbound calls.",
        recommended_outreach:
          "Hi, we help roofing owners tighten lead response and close rate with less admin overhead. Based on your profile, I can share a practical 30-day workflow to improve conversion this month. Open to a short owner-to-owner call?",
        created_at: "2026-03-30T08:00:00Z"
      }
    ],
    activity: [],
    created_at: "2026-03-30T07:30:00Z",
    updated_at: "2026-03-30T09:05:00Z"
  }
};

export const mockLeadActionsById: Record<string, LeadAction[]> = {
  "1": [
    {
      id: "a1",
      lead_id: "1",
      action_type: "APPROVE_FOR_OUTREACH",
      payload: {},
      created_by: "u1",
      created_at: "2026-03-30T09:00:00Z"
    }
  ]
};

export const mockLeadCommunicationsById: Record<string, LeadCommunication[]> = {
  "1": [
    {
      id: "c1",
      lead_id: "1",
      type: "email",
      direction: "outbound",
      content: "Sent short owner-to-owner intro with 30-day pilot offer.",
      created_by: "u1",
      created_at: "2026-03-30T09:02:00Z"
    },
    {
      id: "c2",
      lead_id: "1",
      type: "email",
      direction: "inbound",
      content: "Interested. Can you share pricing bands before a call?",
      created_by: "u1",
      created_at: "2026-03-30T10:15:00Z"
    }
  ]
};

export const mockLeadFollowupsById: Record<string, LeadFollowup[]> = {
  "1": [
    {
      id: "f1",
      lead_id: "1",
      status: "PENDING",
      due_at: "2026-04-02T14:00:00Z",
      followup_type: "email",
      prompt_text: "Check for reply and send short follow-up if no response.",
      created_by: "u1",
      completed_at: null,
      canceled_at: null,
      created_at: "2026-03-30T14:00:00Z"
    }
  ]
};

export const mockFollowups: FollowupListItem[] = [
  {
    id: "f1",
    lead_id: "1",
    lead_name: "Elliot Park",
    company_name: "Northside Roof Works",
    owner_user_id: "u1",
    owner_name: "Taylor Owner",
    followup_type: "email",
    due_at: "2026-04-02T14:00:00Z",
    status: "PENDING",
    prompt_text: "Check for reply and send short follow-up if no response.",
    created_by: "u1",
    completed_at: null,
    canceled_at: null,
    created_at: "2026-03-30T14:00:00Z"
  },
  {
    id: "f2",
    lead_id: "4",
    lead_name: "Noah Quinn",
    company_name: "Elm Street Eatery",
    owner_user_id: "u2",
    owner_name: "Jordan Analyst",
    followup_type: "call",
    due_at: "2026-03-29T11:00:00Z",
    status: "PENDING",
    prompt_text: "Call owner and reference prior conversation.",
    created_by: "u2",
    completed_at: null,
    canceled_at: null,
    created_at: "2026-03-26T11:00:00Z"
  }
];

export const mockJobs: JobRun[] = [
  {
    id: "job-1",
    job_type: "apollo-import",
    step: "apollo_import",
    status: "SUCCESS",
    created_at: "2026-03-30T08:10:00Z",
    details: { imported: 24, updated: 6, duplicates: 4 }
  },
  {
    id: "job-2",
    job_type: "apollo-import",
    step: "enrichment",
    status: "SUCCESS",
    created_at: "2026-03-30T08:12:00Z",
    details: { enriched: 11 }
  },
  {
    id: "job-3",
    job_type: "score-leads",
    step: "scoring",
    status: "SUCCESS",
    created_at: "2026-03-30T08:15:00Z",
    details: { scored: 30 }
  },
  {
    id: "job-4",
    job_type: "score-leads",
    step: "explanation",
    status: "SUCCESS",
    created_at: "2026-03-30T08:17:00Z",
    details: { explained: 30 }
  }
];
