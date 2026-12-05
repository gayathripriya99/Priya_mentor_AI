
import { useState } from "react";
import {
  Bot, Send, Paperclip, Sparkles, BookOpen,
  Brain, MessageCircle, Plus, User, LoaderCircle,
  FileText
} from "lucide-react";
import api from "../services/api";

const suggestions = [
  { icon: BookOpen, text: "Explain my current lesson" },
  { icon: Brain, text: "Give me a simple example" },
  { icon: MessageCircle, text: "Quiz me on this topic" },
];
export default function AIMentorPanel({
  lessonId,
  lessonTitle,
  chapterId,
  unitId,
}) {
  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [document, setDocument] = useState(null);
  const [error, setError] = useState("");

  const sendMessage = async (value = message) => {
    const question = value.trim();
    if (!question || loading) return;

    setMessages((previous) => [
      ...previous,
      { role: "user", content: question },
    ]);
    setMessage("");
    setLoading(true);
    setError("");

    try {
      const response = await api.post("/api/chat", {
        message: question,
        lesson_id: lessonId || null,
        chapter_id: chapterId || null,
        unit_id: unitId || null,
document_id: document?.document_id || null,
send_mail: true,
system_info: {
  user_agent: navigator.userAgent,
  platform: navigator.platform,
  language: navigator.language,
  lesson_title: lessonTitle || null,
},
      });

      const result = response.data;

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: result.answer || result.response || result.error || "I couldn't generate an answer.",
          source: result.source,
          ticketId: result.ticket_id,
        },
      ]);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to connect to Priya AI. Please check that the backend is running."
      );
    } finally {
      setLoading(false);
    }
  };

  const uploadDocument = async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;

    const allowed = /\.(pdf|docx|txt)$/i.test(file.name);
    if (!allowed) {
      setError("Please upload a PDF, DOCX or TXT file.");
      event.target.value = "";
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setError("Maximum file size is 10 MB.");
      event.target.value = "";
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    try {
      setError("");
      const response = await api.post("/api/documents/upload", formData);
      setDocument(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail || "Document upload failed."
      );
    } finally {
      event.target.value = "";
    }
  };

  return (
    <aside className="ai-panel">
      <div className="ai-panel-header">
        <div className="ai-avatar"><Bot size={22} /></div>
        <div className="ai-heading">
          <h2>Priya AI Mentor</h2>
          <span><i /> Your learning companion</span>
        </div>
        <button
          className="ai-new-chat"
          title="New conversation"
          onClick={() => {
            setMessages([]);
            setError("");
          }}
        >
          <Plus size={19} />
        </button>
      </div>

     <div className="ai-context">
  <Sparkles size={15} />
  <span>
    {lessonTitle
      ? `Learning: ${lessonTitle}`
      : "Your personal learning assistant"}
  </span>
</div>
      <div className="ai-chat-content">
        {messages.length === 0 ? (
          <>
            <div className="ai-welcome">
              <div className="ai-welcome-icon"><Bot size={30} /></div>
              <h3>Hi! I'm Priya ðŸ‘‹</h3>
              <p>Ask questions about your lessons, explore concepts, or practise what you've learned.</p>
            </div>
            <p className="suggestion-label">TRY ASKING</p>
            <div className="ai-suggestions">
              {suggestions.map(({ icon: Icon, text }) => (
                <button key={text} onClick={() => sendMessage(text)}>
                  <Icon size={17} />
                  <span>{text}</span>
                </button>
              ))}
            </div>
          </>
        ) : (
          <div className="chat-messages">
            {messages.map((item, index) => (
              <div className={`chat-message ${item.role}`} key={index}>
                <div className="chat-message-icon">
                  {item.role === "user" ? <User size={15} /> : <Bot size={15} />}
                </div>
                <div className="chat-message-body">
                  <div>{item.content}</div>
                  {item.source && (
                    <small>Source: {item.source}</small>
                  )}
               {item.ticketId && (
  <div className="ticket-notice">
    Your question has been sent to human support.
    Ticket: #{item.ticketId}
  </div>
)}
                </div>
              </div>
            ))}
            {loading && (
              <div className="ai-loading">
                <LoaderCircle size={17} className="spin" />
                Priya is thinking...
              </div>
            )}
          </div>
        )}

        {error && <p className="ai-error">{error}</p>}
      </div>

      {document && (
        <div className="uploaded-document">
          <FileText size={15} />
          <span>{document.filename || "Document uploaded"}</span>
          <button onClick={() => setDocument(null)} aria-label="Remove selected document">Ã—</button>
        </div>
      )}

      <form
        className="ai-composer"
        onSubmit={(event) => {
          event.preventDefault();
          sendMessage();
        }}
      >
        <textarea
          value={message}
          onChange={(event) => setMessage(event.target.value)}
          placeholder="Ask Priya anything..."
          rows={2}
          aria-label="Message Priya AI Mentor"
        />
        <div className="ai-composer-bottom">
          <label className="upload-trigger" title="Upload PDF, DOCX or TXT">
            <Paperclip size={16} />
            <span>Attach</span>
            <input
              type="file"
              accept=".pdf,.docx,.txt"
              hidden
              onChange={uploadDocument}
            />
          </label>
          <button type="submit" disabled={!message.trim() || loading}>
            {loading ? <LoaderCircle size={17} className="spin" /> : <Send size={17} />}
          </button>
        </div>
      </form>
      <p className="ai-disclaimer">AI can make mistakes. Verify important information.</p>
    </aside>
  );
}
