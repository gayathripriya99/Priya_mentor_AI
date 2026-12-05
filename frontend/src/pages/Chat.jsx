import { useState } from "react";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";
import Message from "../components/Message";
import DocumentUpload from "../components/DocumentUpload";
const Chat = () => {
  const { user, logout } = useAuth();
const [selectedDocument, setSelectedDocument] = useState(null);
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const [lessonId, setLessonId] = useState("");
  const [chapterId, setChapterId] = useState("");
  const [unitId, setUnitId] = useState("");

  const askQuestion = async (e) => {
    e.preventDefault();

    if (!question.trim() || loading) return;

    const currentQuestion = question.trim();

    setMessages((prev) => [
      ...prev,
      { sender: "user", text: currentQuestion },
    ]);

    setQuestion("");
    setLoading(true);

    try {
     const response = await api.post("/api/chat", {
  message: currentQuestion,

  lesson_id: lessonId ? Number(lessonId) : null,
  chapter_id: chapterId ? Number(chapterId) : null,
  unit_id: unitId ? Number(unitId) : null,

  // When selected, query the uploaded document's RAG index.
  document_id: selectedDocument?.document_id || null,

  system_info: {
    user_agent: navigator.userAgent,
    platform: navigator.platform,
    language: navigator.language,
  },
});

      const data = response.data;

      setMessages((prev) => [
        ...prev,
        {
          sender: "bot",
          text: data.answer,
          source: data.source,
          ticketId: data.ticket_id,
        },
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          sender: "bot",
          text:
            error.response?.data?.detail ||
            "Sorry, something went wrong. Please try again or contact support.",
          source: "fallback",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleDocumentUploaded = (document) => {
  setSelectedDocument(document);
};
  return (
    <div className="chat-page">
      <header className="topbar">
        <div>
          <h2>Priya Mentor AI</h2>
          <small>Welcome, {user?.name || user?.email}</small>
        </div>

        <button onClick={logout}>Logout</button>
      </header>

      <main className="chat-container">
        <div className="chat-heading">
          <h1>How can I help you learn today?</h1>
          <p>Ask questions about your lessons, chapters and units.</p>
        </div>

        <div className="lesson-context">
          <input
            placeholder="Lesson ID (optional)"
            value={lessonId}
            onChange={(e) => setLessonId(e.target.value)}
            type="number"
          />

          <input
            placeholder="Chapter ID (optional)"
            value={chapterId}
            onChange={(e) => setChapterId(e.target.value)}
            type="number"
          />

          <input
            placeholder="Unit ID (optional)"
            value={unitId}
            onChange={(e) => setUnitId(e.target.value)}
            type="number"
          />
        </div>

<DocumentUpload
  onUploaded={handleDocumentUploaded}
  selectedDocument={selectedDocument}
/>


        <div className="messages">
          {messages.length === 0 && (
            <div className="welcome-message">
              <h3>Hello! I'm your AI learning mentor.</h3>
              <p>
                Tell me what you are struggling with, and I'll help you.
              </p>
            </div>
          )}

          {messages.map((message, index) => (
            <Message key={index} message={message} />
          ))}

          {loading && (
            <div className="typing">Mentor is thinking...</div>
          )}
        </div>

        <form className="chat-input" onSubmit={askQuestion}>
          <input
            placeholder="Ask your learning question..."
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            disabled={loading}
          />

          <button disabled={loading || !question.trim()}>
            {loading ? "..." : "Send"}
          </button>
        </form>
      </main>
    </div>
  );
};

export default Chat;
