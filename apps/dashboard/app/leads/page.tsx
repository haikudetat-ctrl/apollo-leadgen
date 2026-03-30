import Link from "next/link";

import { LeadsTable } from "@/components/leads-table";
import { fetchLeads } from "@/lib/api";

export default async function LeadsPage() {
  const leads = await fetchLeads();

  return (
    <section className="grid">
      <div>
        <h1 className="h1" style={{ fontFamily: "var(--font-display)" }}>
          Leads
        </h1>
        <p className="muted">Filter by vertical/status and inspect score-backed qualification decisions.</p>
      </div>

      <LeadsTable leads={leads} />

      <div className="muted" style={{ fontSize: "0.88rem" }}>
        Detail route example: <Link href="/leads/1">/leads/1</Link>
      </div>
    </section>
  );
}
