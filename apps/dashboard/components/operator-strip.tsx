"use client";

import { useMemo, useState, useTransition } from "react";

import { cancelFollowup, completeFollowup, createLeadAction, createLeadFollowup, fetchLeadFollowups } from "@/lib/api";
import type {
  CommunicationDirection,
  CommunicationType,
  FollowupType,
  LeadAction,
  LeadActionType,
  LeadCommunication,
  LeadDetail,
  LeadFollowup
} from "@/lib/types";

interface OperatorStripProps {
  initialLead: LeadDetail;
  initialActions: LeadAction[];
  initialCommunications: LeadCommunication[];
  initialFollowups: LeadFollowup[];
}

type ModalMode = "contacted" | "responded" | null;

function fitBucket(score: number | null | undefined): string {
  if (score == null) {
    return "Unknown";
  }
  if (score >= 85) {
    return "High Fit";
  }
  if (score >= 70) {
    return "Medium Fit";
  }
  if (score >= 55) {
    return "Low Fit";
  }
  return "Poor Fit";
}

function normalizeChannel(channel: string): CommunicationType {
  const c = channel.trim().toLowerCase();
  if (c === "email" || c === "sms" || c === "linkedin" || c === "call" || c === "note") {
    return c;
  }
  return "note";
}

function defaultDueAtLocal(): string {
  const due = new Date(Date.now() + 3 * 24 * 60 * 60 * 1000);
  return due.toISOString().slice(0, 16);
}

export function OperatorStrip({ initialLead, initialActions, initialCommunications, initialFollowups }: OperatorStripProps) {
  const [lead, setLead] = useState<LeadDetail>(initialLead);
  const [actions, setActions] = useState<LeadAction[]>(initialActions);
  const [communications, setCommunications] = useState<LeadCommunication[]>(initialCommunications);
  const [followups, setFollowups] = useState<LeadFollowup[]>(initialFollowups);
  const [isPending, startTransition] = useTransition();
  const [error, setError] = useState<string | null>(null);
  const [modalMode, setModalMode] = useState<ModalMode>(null);
  const [channel, setChannel] = useState<CommunicationType>("email");
  const [message, setMessage] = useState<string>("");
  const [newFollowupType, setNewFollowupType] = useState<FollowupType>("email");
  const [newFollowupDueAt, setNewFollowupDueAt] = useState<string>(defaultDueAtLocal());
  const [newFollowupPrompt, setNewFollowupPrompt] = useState<string>("Check for reply and send short follow-up if no response.");

  const latestScore = useMemo(() => lead.scores[0] ?? null, [lead.scores]);
  const pendingFollowups = useMemo(() => followups.filter((item) => item.status === "PENDING"), [followups]);

  function runAction(actionType: LeadActionType, payload?: Record<string, unknown>) {
    startTransition(() => {
      void (async () => {
        setError(null);
        const result = await createLeadAction(lead.id, actionType, payload);
        if (!result) {
          setError("Action failed. Check API availability and auth headers.");
          return;
        }

        setLead((prev) => ({ ...prev, status: result.status, stale_at: result.stale_at }));
        setActions((prev) => [result.action, ...prev]);

        if (actionType === "MARK_CONTACTED" || actionType === "MARK_RESPONDED") {
          const communicationDirection: CommunicationDirection = actionType === "MARK_CONTACTED" ? "outbound" : "inbound";
          setCommunications((prev) => [
            ...prev,
            {
              id: `tmp-${result.action.id}`,
              lead_id: lead.id,
              type: normalizeChannel(String(payload?.channel ?? "note")),
              direction: communicationDirection,
              content: String(payload?.content ?? ""),
              created_by: result.action.created_by,
              created_at: result.action.created_at
            }
          ]);
        }

        const refreshedFollowups = await fetchLeadFollowups(lead.id);
        setFollowups(refreshedFollowups);
      })();
    });
  }

  function openContactedModal() {
    setModalMode("contacted");
    setChannel("email");
    setMessage(latestScore?.recommended_outreach ?? "");
  }

  function openRespondedModal() {
    setModalMode("responded");
    setChannel("note");
    setMessage("");
  }

  function closeModal() {
    setModalMode(null);
    setMessage("");
  }

  function submitModal() {
    const normalized = message.trim();
    if (!normalized) {
      setError("Message content is required.");
      return;
    }

    if (modalMode === "contacted") {
      runAction("MARK_CONTACTED", { channel, content: normalized });
    } else if (modalMode === "responded") {
      runAction("MARK_RESPONDED", { channel, content: normalized });
    }
    closeModal();
  }

  function submitFollowup() {
    const prompt = newFollowupPrompt.trim();
    if (!prompt) {
      setError("Follow-up prompt is required.");
      return;
    }

    const due = new Date(newFollowupDueAt);
    if (Number.isNaN(due.getTime())) {
      setError("Valid due date is required.");
      return;
    }

    startTransition(() => {
      void (async () => {
        setError(null);
        const created = await createLeadFollowup(lead.id, due.toISOString(), newFollowupType, prompt);
        if (!created) {
          setError("Unable to create follow-up.");
          return;
        }
        setFollowups((prev) => [...prev, created].sort((a, b) => new Date(a.due_at).getTime() - new Date(b.due_at).getTime()));
        setNewFollowupPrompt("Check for reply and send short follow-up if no response.");
      })();
    });
  }

  function markFollowupComplete(followupId: string) {
    startTransition(() => {
      void (async () => {
        setError(null);
        const updated = await completeFollowup(followupId);
        if (!updated) {
          setError("Unable to complete follow-up.");
          return;
        }
        setFollowups((prev) => prev.map((item) => (item.id === followupId ? updated : item)));
      })();
    });
  }

  function markFollowupCanceled(followupId: string) {
    startTransition(() => {
      void (async () => {
        setError(null);
        const updated = await cancelFollowup(followupId);
        if (!updated) {
          setError("Unable to cancel follow-up.");
          return;
        }
        setFollowups((prev) => prev.map((item) => (item.id === followupId ? updated : item)));
      })();
    });
  }

  const sortedCommunications = [...communications].sort(
    (a, b) => new Date(a.created_at).getTime() - new Date(b.created_at).getTime()
  );

  const sortedFollowups = [...followups].sort((a, b) => new Date(a.due_at).getTime() - new Date(b.due_at).getTime());

  return (
    <section className="grid">
      <article className="card operator-strip">
        <div>
          <p className="kicker">Score + Fit Bucket</p>
          <p style={{ margin: "0.2rem 0", fontSize: "1.3rem", fontWeight: 700 }}>
            {latestScore?.score_total ?? "-"} / {fitBucket(latestScore?.score_total)}
          </p>
        </div>
        <div>
          <p className="kicker">Owner</p>
          <p style={{ margin: "0.2rem 0" }}>{lead.owner?.full_name ?? "Unassigned"}</p>
        </div>
        <div>
          <p className="kicker">Status</p>
          <p style={{ margin: "0.2rem 0" }}>{lead.status}</p>
        </div>
        <div>
          <p className="kicker">Pain Signals</p>
          <div className="tag-row">
            {(lead.pain_signal_tags ?? []).map((tag) => (
              <span className="tag" key={tag}>
                {tag}
              </span>
            ))}
          </div>
        </div>
        <div>
          <p className="kicker">Recommended Angle</p>
          <p className="muted" style={{ margin: "0.2rem 0" }}>
            {latestScore?.recommended_angle ?? "No angle generated"}
          </p>
        </div>
      </article>

      <article className="card">
        <p className="kicker">Operator Actions</p>
        <div className="button-row">
          <button className="btn" disabled={isPending} onClick={() => runAction("APPROVE_FOR_OUTREACH")}>
            Approve
          </button>
          <button className="btn btn-danger" disabled={isPending} onClick={() => runAction("REJECT")}>
            Reject
          </button>
          <button className="btn" disabled={isPending} onClick={openContactedModal}>
            Mark Contacted
          </button>
          <button className="btn" disabled={isPending} onClick={openRespondedModal}>
            Mark Responded
          </button>
        </div>
        {error ? <p style={{ color: "#b54141" }}>{error}</p> : null}
      </article>

      <article className="card">
        <p className="kicker">Recommended Outreach</p>
        <p style={{ marginTop: "0.4rem" }}>{latestScore?.recommended_outreach ?? "No outreach generated"}</p>
      </article>

      <article className="card">
        <p className="kicker">Next Steps</p>
        <p className="muted" style={{ marginTop: "0.25rem" }}>
          Pending follow-ups: {pendingFollowups.length}
        </p>

        <div className="followup-create">
          <select className="select" value={newFollowupType} onChange={(event) => setNewFollowupType(event.target.value as FollowupType)}>
            <option value="email">email</option>
            <option value="sms">sms</option>
            <option value="linkedin">linkedin</option>
            <option value="call">call</option>
            <option value="note">note</option>
          </select>
          <input
            className="input"
            type="datetime-local"
            value={newFollowupDueAt}
            onChange={(event) => setNewFollowupDueAt(event.target.value)}
          />
          <textarea
            className="input"
            rows={3}
            value={newFollowupPrompt}
            onChange={(event) => setNewFollowupPrompt(event.target.value)}
            placeholder="Follow-up prompt"
          />
          <button className="btn" disabled={isPending} onClick={submitFollowup}>
            Create Follow-up
          </button>
        </div>

        <div className="grid" style={{ gap: "0.5rem", marginTop: "0.8rem" }}>
          {sortedFollowups.length === 0 ? <p className="muted">No follow-ups yet.</p> : null}
          {sortedFollowups.map((item) => {
            const isOverdue = item.status === "PENDING" && new Date(item.due_at).getTime() < Date.now();
            return (
              <div key={item.id} className={`ticket ${isOverdue ? "ticket-overdue" : ""}`} style={{ margin: 0 }}>
                <div className="timeline-meta">
                  <span className={`direction ${item.status === "PENDING" ? "direction-outbound" : "direction-inbound"}`}>
                    {item.status}
                  </span>
                  <span className="muted">{item.followup_type}</span>
                  <span className="muted">Due {new Date(item.due_at).toLocaleString()}</span>
                </div>
                <p style={{ margin: "0.35rem 0" }}>{item.prompt_text}</p>
                {item.status === "PENDING" ? (
                  <div className="button-row" style={{ marginTop: "0.2rem" }}>
                    <button className="btn" disabled={isPending} onClick={() => markFollowupComplete(item.id)}>
                      Mark Complete
                    </button>
                    <button className="btn btn-danger" disabled={isPending} onClick={() => markFollowupCanceled(item.id)}>
                      Cancel
                    </button>
                  </div>
                ) : null}
              </div>
            );
          })}
        </div>
      </article>

      <article className="card">
        <p className="kicker">Communication Timeline</p>
        <div className="grid" style={{ gap: "0.5rem", marginTop: "0.4rem" }}>
          {sortedCommunications.length === 0 ? <p className="muted">No communication logged.</p> : null}
          {sortedCommunications.map((item) => (
            <div key={item.id} className="ticket" style={{ margin: 0 }}>
              <div className="timeline-meta">
                <span className={`direction direction-${item.direction}`}>{item.direction.toUpperCase()}</span>
                <span className="muted">{item.type}</span>
                <span className="muted">{new Date(item.created_at).toLocaleString()}</span>
              </div>
              <p style={{ margin: "0.35rem 0 0" }}>{item.content}</p>
            </div>
          ))}
        </div>
      </article>

      <article className="card">
        <p className="kicker">Action History</p>
        <div className="grid" style={{ gap: "0.5rem", marginTop: "0.4rem" }}>
          {actions.length === 0 ? <p className="muted">No actions yet.</p> : null}
          {actions.map((action) => (
            <div key={action.id} className="ticket" style={{ margin: 0 }}>
              <strong>{action.action_type}</strong>
              <div className="muted" style={{ fontSize: "0.82rem" }}>
                {new Date(action.created_at).toLocaleString()}
              </div>
            </div>
          ))}
        </div>
      </article>

      {modalMode ? (
        <div className="modal-backdrop" role="presentation" onClick={closeModal}>
          <div className="modal" role="dialog" aria-modal="true" onClick={(event) => event.stopPropagation()}>
            <h3 style={{ marginTop: 0 }}>
              {modalMode === "contacted" ? "Log Outbound Communication" : "Log Inbound Response"}
            </h3>
            <label className="kicker" htmlFor="channel-select">
              Channel
            </label>
            <select
              id="channel-select"
              className="select"
              value={channel}
              onChange={(event) => setChannel(normalizeChannel(event.target.value))}
            >
              <option value="email">email</option>
              <option value="sms">sms</option>
              <option value="linkedin">linkedin</option>
              <option value="call">call</option>
              <option value="note">note</option>
            </select>

            <label className="kicker" htmlFor="message-input" style={{ marginTop: "0.8rem", display: "block" }}>
              Message
            </label>
            <textarea
              id="message-input"
              className="input"
              rows={6}
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              placeholder={modalMode === "contacted" ? "Paste exact outbound message" : "Capture exact inbound response"}
            />

            <div className="button-row" style={{ justifyContent: "flex-end" }}>
              <button className="btn" onClick={closeModal}>
                Cancel
              </button>
              <button className="btn" onClick={submitModal}>
                Save
              </button>
            </div>
          </div>
        </div>
      ) : null}
    </section>
  );
}
