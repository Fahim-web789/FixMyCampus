import React, { useState } from "react";
import { useAuth } from "./auth.jsx";

export default function Login() {
  const { login, register } = useAuth();
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ fullName: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const change = (e) => setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }));

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      if (mode === "login") {
        await login(form.email.trim(), form.password);
      } else {
        if (form.fullName.trim().length < 2) throw new Error("Please enter your full name.");
        if (form.password.length < 8) throw new Error("Password must be at least 8 characters.");
        await register(form.fullName.trim(), form.email.trim(), form.password);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth-shell">
      <div className="auth-hero">
        <div className="brand-mark big">F</div>
        <h1 className="auth-title">
          Fix<span>My</span>Campus
        </h1>
        <p className="auth-tagline">
          Report a broken lamp at midnight. Get it fixed before the weekend.
        </p>

        <ul className="hero-list">
          <li>
            <span className="dot" /> AI sorts the category, priority and expected fix time
          </li>
          <li>
            <span className="dot" /> Duplicate detection stops the same report twice
          </li>
          <li>
            <span className="dot" /> Live status updates from the maintenance team
          </li>
        </ul>

        <div className="hero-glow" />
      </div>

      <div className="auth-panel">
        <div className="auth-card">
          <div className="tab-switch">
            <button
              type="button"
              className={mode === "login" ? "active" : ""}
              onClick={() => {
                setMode("login");
                setError("");
              }}
            >
              Log in
            </button>
            <button
              type="button"
              className={mode === "register" ? "active" : ""}
              onClick={() => {
                setMode("register");
                setError("");
              }}
            >
              Create account
            </button>
          </div>

          <h2>{mode === "login" ? "Welcome back" : "Join FixMyCampus"}</h2>
          <p className="muted">
            {mode === "login"
              ? "Log in to report an issue and follow its progress."
              : "Students create a free account with a campus email."}
          </p>

          <form onSubmit={submit} className="auth-form">
            {mode === "register" && (
              <>
                <label htmlFor="fullName">Full name</label>
                <input
                  id="fullName"
                  name="fullName"
                  value={form.fullName}
                  onChange={change}
                  placeholder="Fahim Ahmed"
                  autoComplete="name"
                  required
                />
              </>
            )}

            <label htmlFor="email">Email</label>
            <input
              id="email"
              name="email"
              type="email"
              value={form.email}
              onChange={change}
              placeholder="you@yun.edu"
              autoComplete="email"
              required
            />

            <label htmlFor="password">Password</label>
            <input
              id="password"
              name="password"
              type="password"
              value={form.password}
              onChange={change}
              placeholder={mode === "register" ? "At least 8 characters" : "••••••••"}
              autoComplete={mode === "login" ? "current-password" : "new-password"}
              required
            />

            {error && <div className="alert warning">{error}</div>}

            <button type="submit" className="btn-primary" disabled={busy}>
              {busy
                ? "Please wait..."
                : mode === "login"
                ? "Log in"
                : "Create my account"}
            </button>
          </form>

          <div className="demo-hint">
            <strong>Demo admin</strong>
            <span>admin@fixmycampus.edu · admin12345</span>
          </div>
        </div>
      </div>
    </div>
  );
}
