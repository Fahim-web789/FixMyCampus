import React, { useEffect, useMemo, useState } from "react";
import { api } from "./api.js";
import { useAuth } from "./auth.jsx";

const ROLES = ["student", "staff", "admin"];

export default function Users() {
  const { user: me } = useAuth();
  const [users, setUsers] = useState([]);
  const [error, setError] = useState("");
  const [busyId, setBusyId] = useState(null);
  const [note, setNote] = useState("");

  const load = () =>
    api
      .users()
      .then(setUsers)
      .catch((err) => setError(err.message));

  useEffect(() => {
    load();
  }, []);

  const counts = useMemo(() => {
    const out = { student: 0, staff: 0, admin: 0 };
    users.forEach((u) => {
      out[u.role] = (out[u.role] || 0) + 1;
    });
    return out;
  }, [users]);

  const changeRole = async (target, role) => {
    if (role === target.role) return;
    setBusyId(target.id);
    setError("");
    setNote("");
    try {
      const updated = await api.setRole(target.id, role);
      setUsers((list) =>
        list.map((u) => (u.id === updated.id ? { ...u, role: updated.role } : u))
      );
      setNote(`${updated.full_name} is now ${updated.role}.`);
      // A promoted user keeps their old token, but the backend re-reads the role
      // from the database on every request, so the change is live immediately.
    } catch (err) {
      setError(err.message);
      load();
    } finally {
      setBusyId(null);
    }
  };

  if (error && users.length === 0) return <div className="alert warning">{error}</div>;

  return (
    <div className="panel">
      <div className="panel-head">
        <div>
          <h2>People</h2>
          <p className="muted small">
            Everyone with an account on the platform. Changing a role takes effect
            on their next request.
          </p>
        </div>
        <span className="count-pill">
          {users.length} accounts · {counts.staff || 0} staff · {counts.admin || 0} admin
        </span>
      </div>

      {error && <div className="alert warning">{error}</div>}
      {note && <div className="alert success">{note}</div>}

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
            {users.map((user) => {
              const isMe = me && me.id === user.id;
              return (
                <tr key={user.id}>
                  <td>
                    {user.full_name}
                    {isMe && <span className="chip role-you small"> you</span>}
                  </td>
                  <td className="muted">{user.email}</td>
                  <td>
                    <select
                      className="role-select"
                      value={user.role}
                      disabled={isMe || busyId === user.id}
                      title={
                        isMe
                          ? "You cannot change your own role"
                          : "Change this account's role"
                      }
                      onChange={(event) => changeRole(user, event.target.value)}
                    >
                      {ROLES.map((role) => (
                        <option key={role} value={role}>
                          {role}
                        </option>
                      ))}
                    </select>
                  </td>
                  <td>{user.reports}</td>
                </tr>
              );
            })}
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
//（注：内容由AI生成）
