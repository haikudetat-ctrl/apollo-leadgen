import Link from "next/link";

export function Nav() {
  return (
    <nav className="nav" aria-label="Main">
      <Link href="/">Home</Link>
      <Link href="/leads">Leads</Link>
      <Link href="/pipeline">Pipeline</Link>
      <Link href="/followups">Followups</Link>
      <Link href="/jobs">Jobs</Link>
    </nav>
  );
}
