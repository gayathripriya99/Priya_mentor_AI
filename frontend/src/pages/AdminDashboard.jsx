import { useEffect, useState } from "react";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";

const AdminDashboard = () => {
  const { logout } = useAuth();

  const [tickets, setTickets] = useState([]);
  const [replies, setReplies] = useState({});
  const [error, setError] = useState("");

  const loadTickets = async () => {
    try {
      const response = await api.get("/api/support/tickets");
      setTickets(response.data);
      setError("");
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to load support tickets."
      );
    }
  };

  useEffect(() => {
    loadTickets();
  }, []);

  const sendReply = async (ticketId) => {
    const reply = replies[ticketId]?.trim();

    if (!reply) return;

    try {
      await api.post(`/api/support/tickets/${ticketId}/reply`, {
        reply,
      });

      setReplies((prev) => ({ ...prev, [ticketId]: "" }));
      await loadTickets();
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to send reply."
      );
    }
  };

  return (
    <div className="admin-page">
      <header className="topbar">
        <h2>Support Dashboard</h2>
        <button onClick={logout}>Logout</button>
      </header>

      <main className="admin-content">
        <h1>Escalated Learning Questions</h1>
        <button onClick={loadTickets}>Refresh tickets</button>

        {error && <p className="error">{error}</p>}

        {tickets.map((ticket) => (
          <div className="ticket-card" key={ticket.id}>
            <h3>Ticket #{ticket.id}</h3>
<p><strong>Student:</strong> {ticket.full_name}</p>
<p><strong>Email:</strong> {ticket.email}</p>
<p><strong>User ID:</strong> {ticket.user_id}</p>
            <p><strong>Question:</strong> {ticket.question}</p>
            <p><strong>System:</strong> {JSON.stringify(ticket.system_info)}</p>
            <p><strong>Status:</strong> {ticket.status}</p>

            <textarea
              placeholder="Write your response..."
              value={replies[ticket.id] || ""}
              onChange={(e) =>
                setReplies((prev) => ({
                  ...prev,
                  [ticket.id]: e.target.value,
                }))
              }
            />

            <button onClick={() => sendReply(ticket.id)}>
              Send reply
            </button>
          </div>
        ))}

        {tickets.length === 0 && !error && (
          <p>No support tickets available.</p>
        )}
      </main>
    </div>
  );
};

export default AdminDashboard;