
import { useEffect, useState } from "react";
import ReactMarkdown from "react-markdown";
import "./App.css";

const API = "https://bidshield-backend-bc4s.onrender.com";

function App() {
  const [events, setEvents] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [budget, setBudget] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
const [aiExplanations, setAiExplanations] = useState({});
const [aiLoading, setAiLoading] = useState({});

  const getList = (data, key) => {
    if (Array.isArray(data)) return data;
    return data?.[key] || [];
  };
  async function getAIExplanation(alertId) {
  setAiLoading((prev) => ({ ...prev, [alertId]: true }));

  try {
    const response = await fetch(
      `${API}/ai-explanation/${alertId}`
    );

    if (!response.ok) {
      throw new Error("Failed to get AI explanation.");
    }

    const data = await response.json();

    setAiExplanations((prev) => ({
      ...prev,
      [alertId]: data.ai_explanation,
    }));
  } catch (err) {
    console.error("Gemini error:", err);
    setAiExplanations((prev) => ({
      ...prev,
      [alertId]: "Unable to generate AI explanation. Please try again.",
    }));
  } finally {
    setAiLoading((prev) => ({ ...prev, [alertId]: false }));
  }
}

  async function loadDashboard() {
    setLoading(true);
    setError("");

    try {
      const [eventRes, alertRes, budgetRes] = await Promise.all([
        fetch(`${API}/events`),
        fetch(`${API}/alerts`),
        fetch(`${API}/budget-analysis?elapsed_hours=5`),
      ]);

      if (!eventRes.ok || !alertRes.ok || !budgetRes.ok) {
        throw new Error("Backend API returned an error.");
      }

      const eventData = await eventRes.json();
      const alertData = await alertRes.json();
      const budgetData = await budgetRes.json();

      setEvents(getList(eventData, "events"));
      setAlerts(getList(alertData, "alerts"));
      setBudget(budgetData);
    } catch (err) {
      console.error("Dashboard API error:", err);
      setError(
        "Cannot connect to BidShield API. Check whether FastAPI is running."
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDashboard();
  }, []);

  const money = (value) =>
    `$${Number(value || 0).toFixed(2)}`;

  return (
    <div className="dashboard">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">B</div>
          <span>BidShield</span>
        </div>

        <div className="nav-label">MONITORING</div>
        <div className="nav-item active">▦ Overview</div>
        <div className="nav-item">◉ Traffic Analysis</div>
        <div className="nav-item">◈ Budget Protection</div>
        <div className="nav-item">⚑ Security Alerts</div>

        <div className="sidebar-bottom">
          <div className="system-dot"></div>
          <span>BidShield System</span>
          <small>Local environment</small>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <p className="eyebrow">
              AD-TECH INTELLIGENCE PLATFORM
            </p>
            <h1>Dashboard Overview</h1>
            <p className="subtitle">
              Monitor advertising traffic and protect campaign budgets.
            </p>
          </div>

          <button className="refresh-btn" onClick={loadDashboard}>
            ↻ Refresh Data
          </button>
        </header>

        <section className="status-banner">
          <div>
            <span className="live-dot"></span>
            <strong>Monitoring Dashboard</strong>
            <span className="status-text">Live API connection</span>
          </div>
          <span className="environment">DEVELOPMENT</span>
        </section>

        {error && <div className="error-box">{error}</div>}

        <section className="section-heading">
          <h2>Performance Summary</h2>
          <span>Campaign: campaign_001</span>
        </section>

        <section className="stats-grid">
          <div className="stat-card">
            <div className="stat-top">
              <span>Total Ad Events</span>
              <span className="stat-icon blue">▦</span>
            </div>
            <h3>{loading ? "—" : events.length}</h3>
            <p>Events recorded in database</p>
          </div>

          <div className="stat-card">
            <div className="stat-top">
              <span>Security Alerts</span>
              <span className="stat-icon red">⚑</span>
            </div>
            <h3>{loading ? "—" : alerts.length}</h3>
            <p>Suspicious activity alerts</p>
          </div>

          <div className="stat-card">
            <div className="stat-top">
              <span>Campaign Spend</span>
              <span className="stat-icon purple">$</span>
            </div>
            <h3>
              {loading ? "—" : money(budget?.total_spent)}
            </h3>
            <p>Recorded advertising cost</p>
          </div>

          <div className="stat-card">
            <div className="stat-top">
              <span>Remaining Budget</span>
              <span className="stat-icon green">◈</span>
            </div>
            <h3>
              {loading ? "—" : money(budget?.budget_remaining)}
            </h3>
            <p>Available campaign budget</p>
          </div>
        </section>

        <section className="content-grid">
          <div className="panel budget-panel">
            <div className="panel-heading">
              <div>
                <h2>Budget Protection</h2>
                <p>Campaign spending overview</p>
              </div>
              <span className="panel-symbol">◈</span>
            </div>

            <div className="budget-amount">
              <span>Campaign Budget</span>
              <strong>
                {loading ? "—" : money(budget?.campaign_budget)}
              </strong>
            </div>

            <div className="progress-track">
              <div
                className="progress-fill"
                style={{
                  width: `${Math.min(
                    100,
                    Math.max(
                      0,
                      ((Number(budget?.total_spent) || 0) /
                        (Number(budget?.campaign_budget) || 1)) *
                        100
                    )
                  )}%`,
                }}
              ></div>
            </div>

            <div className="budget-footer">
              <span>
                Spent: {loading ? "—" : money(budget?.total_spent)}
              </span>
              <span>
                Status:{" "}
                <strong>{budget?.status || "Loading"}</strong>
              </span>
            </div>
          </div>

          <div className="panel alerts-panel">
            <div className="panel-heading">
              <div>
                <h2>Recent Security Alerts</h2>
                <p>Detected suspicious traffic activity</p>
              </div>
              <span className="alert-count">{alerts.length}</span>
            </div>

            {alerts.length === 0 ? (
              <div className="empty-state">
                No security alerts available.
              </div>
            ) : (
              alerts.slice(-4).reverse().map((alert, index) => (
                <div
                  className="alert-row"
                  key={alert.alert_id || index}
                >
                  <span className="alert-indicator">!</span>
                  <div>
                    <strong>
                      {alert.reason || "Suspicious traffic detected"}
                    </strong>
                    <p>
                      User: {alert.user_id} · IP: {alert.ip_address}
                    </p>
                    <button
  className="ai-btn"
  onClick={() => getAIExplanation(alert.alert_id)}
  disabled={aiLoading[alert.alert_id]}
>
  {aiLoading[alert.alert_id]
    ? "Generating..."
    : "✨ AI Investigation"}
</button>

{aiExplanations[alert.alert_id] && (
  <div className="ai-explanation">
    <strong>Gemini AI Analysis</strong>
   <div className="ai-markdown">
  <ReactMarkdown>
    {aiExplanations[alert.alert_id]}
  </ReactMarkdown>
</div>
  </div>
)}
                  </div>
                </div>
              ))
            )}
          </div>
        </section>

        <section className="panel events-panel">
          <div className="panel-heading">
            <div>
              <h2>Recent Ad Events</h2>
              <p>Latest events received by BidShield</p>
            </div>
            <span className="event-count">
              {events.length} events
            </span>
          </div>

          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>EVENT ID</th>
                  <th>EVENT TYPE</th>
                  <th>USER</th>
                  <th>IP ADDRESS</th>
                  <th>COST</th>
                </tr>
              </thead>

              <tbody>
                {events.length === 0 ? (
                  <tr>
                    <td colSpan="5" className="empty-state">
                      {loading
                        ? "Loading events..."
                        : "No events available."}
                    </td>
                  </tr>
                ) : (
                  events.slice(-8).reverse().map((event, index) => (
                    <tr key={event.event_id || index}>
                      <td>
                        {event.event_id?.slice(0, 12) || "—"}
                      </td>
                      <td>
                        <span
                          className={`event-type ${event.event_type}`}
                        >
                          {event.event_type}
                        </span>
                      </td>
                      <td>{event.user_id}</td>
                      <td>{event.ip_address}</td>
                      <td>{money(event.cost)}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </section>

        <footer>
          BidShield · Intelligent Ad Traffic Quality & Budget Protection System
        </footer>
      </main>
    </div>
  );
}

export default App;
