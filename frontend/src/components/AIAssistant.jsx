import { Bot, SendHorizonal } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { submitChatMessage } from '../features/chat/chatSlice.js';
import ChatMessage from './ChatMessage.jsx';

export default function AIAssistant() {
  const dispatch = useDispatch();
  const { messages, sending, error } = useSelector((state) => state.chat);
  const [draft, setDraft] = useState('');
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, sending]);

  const submit = (event) => {
    event.preventDefault();
    const message = draft.trim();
    if (!message || sending) return;
    dispatch(submitChatMessage(message));
    setDraft('');
  };

  return (
    <section className="assistant-panel">
      <header className="assistant-header">
        <div className="assistant-icon">
          <Bot size={21} />
        </div>
        <div>
          <h2>AI Assistant</h2>
          <p>Log interaction details here via chat</p>
        </div>
      </header>

      <div className="conversation">
        {messages.map((message) => (
          <ChatMessage key={message.id} message={message} />
        ))}
        {sending && (
          <div className="chat-message assistant">
            <div className="message-bubble muted">Working with the CRM tools...</div>
          </div>
        )}
        <div ref={endRef} />
      </div>

      {error && <div className="chat-error">{error}</div>}

      <form className="composer" onSubmit={submit}>
        <textarea
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
          placeholder="Describe Interaction..."
          rows={2}
          disabled={sending}
        />
        <button type="submit" disabled={sending || !draft.trim()} aria-label="Send interaction to AI Assistant">
          <span>AI Log</span>
          <SendHorizonal size={19} />
        </button>
      </form>
    </section>
  );
}

