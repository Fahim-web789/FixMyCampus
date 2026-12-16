import React from "react";
import { AuthProvider, useAuth } from "./auth.jsx";
import Login from "./Login.jsx";
import { useState } from "react";
import ReportForm from "./ReportForm.jsx";
import TicketList from "./TicketList.jsx";

export default function App() {
  return <AuthProvider><Reports /></AuthProvider>;
}

function Reports() {
  const { user, booting, logout } = useAuth();
  const [view, setView] = useState("report");

  if (booting) return null;
  if (!user) return <Login />;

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
        <button type="button" onClick={logout}>Log out</button>
      </div>

      <div className="content-area">
        {view === "report" && <ReportForm />}
        {view === "list" && <TicketList />}
      </div>
    </main>
  );
}
