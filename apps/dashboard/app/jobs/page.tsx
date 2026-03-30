import { fetchJobs } from "@/lib/api";

export default async function JobsPage() {
  const jobs = await fetchJobs();

  return (
    <section className="grid">
      <div>
        <h1 className="h1" style={{ fontFamily: "var(--font-display)" }}>
          Jobs
        </h1>
        <p className="muted">Import/scoring/digest job run history for scheduler observability.</p>
      </div>

      <div className="table-wrap">
        <table className="table">
          <thead>
            <tr>
              <th>Job</th>
              <th>Step</th>
              <th>Status</th>
              <th>Created</th>
              <th>Details</th>
            </tr>
          </thead>
          <tbody>
            {jobs.map((job) => (
              <tr key={job.id}>
                <td>{job.job_type}</td>
                <td>{job.step}</td>
                <td>{job.status}</td>
                <td>{new Date(job.created_at).toLocaleString()}</td>
                <td>
                  <code>{JSON.stringify(job.details ?? {})}</code>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
