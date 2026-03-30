import { pipelineOrder } from "@/lib/mock-data";
import type { LeadListItem } from "@/lib/types";

interface PipelineBoardProps {
  leads: LeadListItem[];
}

export function PipelineBoard({ leads }: PipelineBoardProps) {
  return (
    <section className="kanban" aria-label="Pipeline board">
      {pipelineOrder.map((status) => {
        const column = leads.filter((lead) => lead.status === status);
        return (
          <article className="column" key={status}>
            <header>
              {status} ({column.length})
            </header>
            {column.map((lead) => (
              <div className="ticket" key={lead.id}>
                <div style={{ fontWeight: 700 }}>{lead.company_name}</div>
                <div className="muted" style={{ fontSize: "0.82rem" }}>
                  {lead.contact_name}
                </div>
                <div style={{ marginTop: "0.3rem" }}>
                  <span className="badge">Score {lead.score_total ?? "-"}</span>
                </div>
              </div>
            ))}
          </article>
        );
      })}
    </section>
  );
}
