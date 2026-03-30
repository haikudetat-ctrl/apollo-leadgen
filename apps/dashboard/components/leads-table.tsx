"use client";

import Link from "next/link";
import { useMemo, useState } from "react";

import type { LeadListItem } from "@/lib/types";

interface LeadsTableProps {
  leads: LeadListItem[];
}

export function LeadsTable({ leads }: LeadsTableProps) {
  const [vertical, setVertical] = useState<string>("all");
  const [status, setStatus] = useState<string>("all");
  const [painTag, setPainTag] = useState<string>("all");
  const [query, setQuery] = useState<string>("");

  const allPainTags = useMemo(() => {
    return [...new Set(leads.flatMap((lead) => lead.pain_signal_tags))].sort();
  }, [leads]);

  const filtered = useMemo(() => {
    return leads.filter((lead) => {
      const verticalOk = vertical === "all" || lead.vertical === vertical;
      const statusOk = status === "all" || lead.status === status;
      const painTagOk = painTag === "all" || lead.pain_signal_tags.includes(painTag);
      const queryOk =
        query.trim() === "" ||
        `${lead.company_name} ${lead.contact_name} ${lead.city}`.toLowerCase().includes(query.toLowerCase());
      return verticalOk && statusOk && painTagOk && queryOk;
    });
  }, [leads, painTag, query, status, vertical]);

  return (
    <>
      <div className="controls">
        <input
          className="input"
          placeholder="Search company, contact, city"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
        />
        <select className="select" value={vertical} onChange={(event) => setVertical(event.target.value)}>
          <option value="all">All verticals</option>
          <option value="roofing">Roofing</option>
          <option value="restaurants">Restaurants</option>
        </select>
        <select className="select" value={status} onChange={(event) => setStatus(event.target.value)}>
          <option value="all">All statuses</option>
          <option value="NEW">NEW</option>
          <option value="QUALIFIED">QUALIFIED</option>
          <option value="REVIEWING">REVIEWING</option>
          <option value="READY_TO_CONTACT">READY_TO_CONTACT</option>
          <option value="CONTACTED">CONTACTED</option>
          <option value="RESPONDED">RESPONDED</option>
          <option value="CLOSED_WON">CLOSED_WON</option>
          <option value="CLOSED_LOST">CLOSED_LOST</option>
          <option value="DISQUALIFIED">DISQUALIFIED</option>
        </select>
        <select className="select" value={painTag} onChange={(event) => setPainTag(event.target.value)}>
          <option value="all">All pain tags</option>
          {allPainTags.map((tag) => (
            <option value={tag} key={tag}>
              {tag}
            </option>
          ))}
        </select>
      </div>

      <div className="table-wrap">
        <table className="table">
          <thead>
            <tr>
              <th>Company</th>
              <th>Vertical</th>
              <th>Contact</th>
              <th>Location</th>
              <th>Status</th>
              <th>Pain Signals</th>
              <th>Score</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((lead) => (
              <tr key={lead.id}>
                <td>
                  <Link href={`/leads/${lead.id}`}>{lead.company_name}</Link>
                </td>
                <td>{lead.vertical}</td>
                <td>{lead.contact_name}</td>
                <td>
                  {lead.city}, {lead.state}
                </td>
                <td>{lead.status}</td>
                <td>
                  <div className="tag-row">
                    {lead.pain_signal_tags.map((tag) => (
                      <span className="tag" key={`${lead.id}-${tag}`}>
                        {tag}
                      </span>
                    ))}
                  </div>
                </td>
                <td>{lead.score_total}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
