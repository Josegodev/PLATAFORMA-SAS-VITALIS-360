import { useState } from 'react';
import { api } from '../api/client.js';

export function ChatWidget({ user }) {
  const [message, setMessage] = useState('');
  const [items, setItems] = useState([]);

  async function send(event) {
    event.preventDefault();
    if (!message.trim()) return;
    const current = message;
    setMessage('');
    const data = await api('/api/chat/message', {
      method: 'POST',
      body: JSON.stringify({ user_id: user.id, message: current })
    });
    setItems([...items, { sender: 'Tu', text: current }, { sender: 'EAP Vital', text: data.reply }]);
  }

  return (
    <section>
      <h2>ChatWidget EAP Vital</h2>
      <div className="chat-log" aria-label="Mensajes chat">
        {items.map((item, index) => <p key={index}><strong>{item.sender}:</strong> {item.text}</p>)}
      </div>
      <form onSubmit={send} className="chat-form">
        <input aria-label="Mensaje" value={message} onChange={(e) => setMessage(e.target.value)} placeholder="Cuéntame como estas" />
        <button type="submit">Enviar</button>
      </form>
    </section>
  );
}
