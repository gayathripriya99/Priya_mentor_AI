const Message = ({ message }) => {
  return (
    <div className={`message ${message.sender}`}>
      <div className="message-content">
        <strong>
          {message.sender === "user" ? "You" : "Priya Mentor AI"}
        </strong>

        <p>{message.text}</p>

        {message.source && (
          <small>Source: {message.source}</small>
        )}

        {message.ticketId && (
          <div className="ticket-notice">
            Your question has been sent to human support.
            Ticket: {message.ticketId}
          </div>
        )}
      </div>
    </div>
  );
};

export default Message;