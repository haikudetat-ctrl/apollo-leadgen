import { notFound } from "next/navigation";

import { OperatorStrip } from "@/components/operator-strip";
import { fetchLead, fetchLeadActions, fetchLeadCommunications, fetchLeadFollowups } from "@/lib/api";

export default async function LeadDetailPage({ params }: { params: { id: string } }) {
  const [lead, actions, communications, followups] = await Promise.all([
    fetchLead(params.id),
    fetchLeadActions(params.id),
    fetchLeadCommunications(params.id),
    fetchLeadFollowups(params.id)
  ]);

  if (!lead) {
    notFound();
  }

  return (
    <section className="grid">
      <div>
        <h1 className="h1" style={{ fontFamily: "var(--font-display)" }}>
          {lead.company_name}
        </h1>
        <p className="muted">Operator workspace for review, decisioning, and outreach progression.</p>
      </div>

      <OperatorStrip
        initialLead={lead}
        initialActions={actions}
        initialCommunications={communications}
        initialFollowups={followups}
      />
    </section>
  );
}
