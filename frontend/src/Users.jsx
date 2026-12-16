import React, { useEffect, useState } from "react";
import { api } from "./api.js";

export default function Users() {
  const [users, setUsers] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .users()
      .then(setUsers)
      .catch((err) => setError(err.message));
  }, []);

  if (error) return <div className="alert warning">{error}</div>;

  return (
    <div className="panel">
      <div className="panel-head">
        <div>
          <h2>People</h2>
          <p className="muted small">Everyone with an account on the platform.</p>
        </div>
        <span className="count-pill">{users.length} accounts</span>
      </div>

      <div className="table-wrap">
        <table className="table">
          <thead>
            <tr>
              <th>Name</th>
              <th>Email</th>
              <th>Role</th>
              <th>Reports</th>
            </tr>
          </thead>
          <tbody>
            {users.map((user) => (
              <tr key={user.id}>
                <td>{user.full_name}</td>
                <td className="muted">{user.email}</td>
                <td>
                  <span className={`chip role-${user.role}`}>{user.role}</span>
                </td>
                <td>{user.reports}</td>
              </tr>
            ))}
            {users.length === 0 && (
              <tr>
                <td colSpan={4} className="muted">
                  No accounts yet.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
