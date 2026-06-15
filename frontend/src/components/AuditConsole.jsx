import { useEffect, useState } from 'react';
import { api } from '../api/client.js';

export function AuditConsole({ user }) {
  const [filter, setFilter] = useState('');
  const [events, setEvents] = useState([]);

  useEffect(() => {
    const suffix = filter ? `&event_type=${encodeURIComponent(filter)}` : '';
    api(`/api/audit?user_id=${user.id}${suffix}`).then((data) => setEvents(data.events));
  }, [user.id, filter]);

  return (
    <section className="card wide">
      <h1>Consola auditoria</h1>
      <input aria-label="Filtro evento" value={filter} onChange={(e) => setFilter(e.target.value)} placeholder="Filtrar por evento" />
      <div className="audit-list">
        {events.map((event) => (
          <article key={event.id}>
            <strong>{event.event_type}</strong>
            <span>{event.timestamp}</span>
            <code>{event.metadata_json}</code>
          </article>
        ))}
      </div>
    </section>
  );
}
