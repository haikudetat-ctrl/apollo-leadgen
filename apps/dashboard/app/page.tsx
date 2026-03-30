import { fetchLeads, fetchJobs } from "@/lib/api";

export default async function HomePage() {
  const [leads, jobs] = await Promise.all([fetchLeads(), fetchJobs()]);

  const qualified = leads.filter((lead) => ["QUALIFIED", "READY_TO_CONTACT"].includes(lead.status)).length;
  const scoreCount = leads.filter((lead) => lead.score_total != null).length;
  const avgScore = scoreCount
    ? Math.round(leads.reduce((acc, lead) => acc + (lead.score_total ?? 0), 0) / scoreCount)
    : 0;

  return (
    <section>
      <h1 className="h1" style={{ fontFamily: "var(--font-display)" }}>
        Lead Qualification Overview
      </h1>
      <p className="muted">Roofing + restaurants only. Deterministic score, LLM-generated explanation layer.</p>

      <div className="grid stats">
        <article className="card">
          <p className="kicker">Total Leads</p>
          <p className="big">{leads.length}</p>
        </article>
        <article className="card">
          <p className="kicker">Qualified Queue</p>
          <p className="big">{qualified}</p>
        </article>
        <article className="card">
          <p className="kicker">Average Score</p>
          <p className="big">{avgScore}</p>
        </article>
        <article className="card">
          <p className="kicker">Recent Jobs</p>
          <p className="big">{jobs.length}</p>
        </article>
      </div>
    </section>
  );
}
