import React from 'react';
import { useState } from "react";
import ReportForm from "./ReportForm.jsx";
import TicketList from "./TicketList.jsx";

export default function App() {
  const [view, setView] = useState("report");

  return (
    <main className="app-container">
      <header className="app-header">
        <h1>FixMyCampus</h1>
        <p>AI-Powered Campus Issue Reporting</p>
      </header>

      <div className="view-switch">
        <button onClick={() => setView("report")} className={view === "report" ? "active" : ""}>
          Report Issue
        </button>
        <button onClick={() => setView("list")} className={view === "list" ? "active" : ""}>
          View Tickets
        </button>
      </div>

      <div className="content-area">
        {view === "report" && <ReportForm />}
        {view === "list" && <TicketList />}
      </div>
    </main>
  );
}
