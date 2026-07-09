import ToolBadge from './ToolBadge.jsx';

export default function ChatMessage({ message }) {
  return (
    <div className={`chat-message ${message.role}`}>
      <div className="message-bubble">
        <p>{message.content}</p>
        {message.toolsUsed?.length > 0 && (
          <div className="tool-row">
            {message.toolsUsed.map((tool) => (
              <ToolBadge key={tool} name={tool} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

