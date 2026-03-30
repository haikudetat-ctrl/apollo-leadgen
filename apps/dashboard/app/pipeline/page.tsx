import { PipelineBoard } from "@/components/pipeline-board";
import { fetchLeads } from "@/lib/api";

export default async function PipelinePage() {
  const leads = await fetchLeads();

  return (
    <section className="grid">
      <div>
        <h1 className="h1" style={{ fontFamily: "var(--font-display)" }}>
          Pipeline Kanban
        </h1>
        <p className="muted">Operational status tracking from NEW to CLOSED outcomes.</p>
      </div>
      <PipelineBoard leads={leads} />
    </section>
  );
}
