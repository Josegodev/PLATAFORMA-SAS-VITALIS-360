import { useState } from 'react';
import { api } from '../api/client.js';

export function SurveyForm({ user, onResult }) {
  const [form, setForm] = useState({ energy: 3, stress: 3, mood: 3 });
  const [error, setError] = useState('');

  function update(field, value) {
    setForm({ ...form, [field]: Number(value) });
  }

  async function submit(event) {
    event.preventDefault();
    setError('');
    try {
      const result = await api('/api/surveys/weekly', {
        method: 'POST',
        body: JSON.stringify({ user_id: user.id, ...form })
      });
      onResult(result);
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <form className="survey" onSubmit={submit}>
      <label>Energia<input aria-label="Energia" type="range" min="1" max="5" value={form.energy} onChange={(e) => update('energy', e.target.value)} />{form.energy}</label>
      <label>Estres<input aria-label="Estres" type="range" min="1" max="5" value={form.stress} onChange={(e) => update('stress', e.target.value)} />{form.stress}</label>
      <label>Animo<input aria-label="Animo" type="range" min="1" max="5" value={form.mood} onChange={(e) => update('mood', e.target.value)} />{form.mood}</label>
      <button type="submit">Enviar encuesta</button>
      {error && <p className="error">{error}</p>}
    </form>
  );
}
