import Link from "next/link";

import { fetchFollowups } from "@/lib/api";

export default async function FollowupsPage() {
  const items = await fetchFollowups();

  return (
    <section className="grid">
      <div>
        <h1 className="h1" style={{ fontFamily: "var(--font-display)" }}>
          Follow-ups
        </h1>
        <p className="muted">Planned next steps across all leads with overdue visibility.</p>
      </div>

      <div className="table-wrap">
        <table className="table">
          <thead>
            <tr>
              <th>Lead Name</th>
              <th>Company</th>
              <th>Owner</th>
              <th>Type</th>
              <th>Due At</th>
              <th>Status</th>
              <th>Prompt</th>
            </tr>
          </thead>
          <tbody>
            {items.map((item) => {
              const isOverdue = item.status === "PENDING" && new Date(item.due_at).getTime() < Date.now();
              return (
                <tr key={item.id} className={isOverdue ? "row-overdue" : ""}>
                  <td>
                    <Link href={`/leads/${item.lead_id}`}>{item.lead_name ?? "-"}</Link>
                  </td>
                  <td>{item.company_name}</td>
                  <td>{item.owner_name ?? "Unassigned"}</td>
                  <td>{item.followup_type}</td>
                  <td>{new Date(item.due_at).toLocaleString()}</td>
                  <td>{item.status}</td>
                  <td>{item.prompt_text}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </section>
  );
}
