import React, { useEffect, useState } from "react";
import { api } from "./api.js";

const priorityBadgeClass = {
  urgent: "badge urgent",
  high: "badge high",
  medium: "badge medium",
  low: "badge low",
};

function TicketCard({ ticket }) {
  const mainCat = ticket.main_category || "Uncategorized";
  const subCat = ticket.sub_category || "-";

  return (
    <div className="ticket-item">
      <div className="ticket-header">
        <h3>
          Ticket #{ticket.id}: {ticket.title}
        </h3>
        <span className={priorityBadgeClass[ticket.priority] || "badge medium"}>
          {(ticket.priority || "medium").toUpperCase()}
        </span>
        <span className="status">{ticket.status}</span>
        {typeof ticket.similarity === "number" && (
          <span className="similarity">
            {(ticket.similarity * 100).toFixed(0)}% match
          </span>
        )}
      </div>

      <p className="ai-summary">
        <strong>AI Summary:</strong> {ticket.summary || "No summary available"}
      </p>

      <p>
        <strong>Category:</strong> {mainCat} / {subCat}
      </p>

      <p>
        <strong>Location:</strong>
        {ticket.campus ? ` ${ticket.campus}` : ""}
        {ticket.apartment ? `, ${ticket.apartment}` : ""}
        {ticket.building_no ? ` Bldg ${ticket.building_no}` : ""}
        {ticket.room ? ` Room ${ticket.room}` : ""}
      </p>

      <p className="desc">{ticket.description}</p>
      <small>Created: {new Date(ticket.created_at).toLocaleString()}</small>
    </div>
  );
}

export default function TicketList() {
  const [tickets, setTickets] = useState([]);
  const [searchQuery, setSearchQuery] = useState("");
  const [searchMode, setSearchMode] = useState("semantic");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [meta, setMeta] = useState({ mode: "all", count: null });

  const loadAllTickets = async () => {
    setLoading(true);
    setError("");
    try {
      const data = await api.listTickets();
      setTickets(Array.isArray(data) ? data : []);
      setMeta({ mode: "all", count: null });
    } catch (err) {
      setError(err.message);
      setTickets([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAllTickets();
  }, []);

  const runSearch = async (event) => {
    event?.preventDefault();
    const query = searchQuery.trim();
    if (!query) {
      loadAllTickets();
      return;
    }

    setLoading(true);
    setError("");
    try {
      const data = await api.searchTickets(query, searchMode);
      setTickets(data?.items || []);
      setMeta({ mode: data?.mode || searchMode, count: data?.count ?? 0 });
    } catch (err) {
      setError(err.message);
      setTickets([]);
    } finally {
      setLoading(false);
    }
  };

  const reset = () => {
    setSearchQuery("");
    loadAllTickets();
  };

  return (
    <div className="card">
      <h2>Submitted Tickets</h2>

      <form className="search-row" onSubmit={runSearch}>
        <input
          type="text"
          placeholder="Search tickets, e.g. light, wifi, leaking pipe..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
        />
        <select value={searchMode} onChange={(e) => setSearchMode(e.target.value)}>
          <option value="semantic">AI Semantic Search</option>
          <option value="keyword">Keyword Search</option>
        </select>
        <button type="submit" disabled={loading}>
          Search
        </button>
        <button type="button" className="ghost" onClick={reset} disabled={loading}>
          Reset
        </button>
      </form>

      {loading && <p className="notice">Loading...</p>}
      {error && <p className="alert warning">{error}</p>}

      {!loading && !error && meta.mode !== "all" && (
        <p className="result-meta">
          {meta.count === 0
            ? `No tickets matched "${searchQuery}".`
            : `${meta.count} result${meta.count === 1 ? "" : "s"} · ${
                meta.mode === "semantic" ? "semantic similarity" : "keyword match"
              }`}
        </p>
      )}

      {!loading && !error && meta.mode === "all" && tickets.length === 0 && (
        <p className="notice">No tickets yet. Submit a report first.</p>
      )}

      {tickets.map((ticket) => (
        <TicketCard key={ticket.id} ticket={ticket} />
      ))}
    </div>
  );
}
