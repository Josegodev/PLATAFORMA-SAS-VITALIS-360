import { useEffect, useState } from 'react';
import { api } from '../api/client.js';

export function HRDashboard({ user }) {
  const [data, setData] = useState(null);

  useEffect(() => {
    api(`/api/dashboard/hr?user_id=${user.id}`).then(setData);
  }, [user.id]);

  if (!data) return <p>Cargando dashboard...</p>;

  return (
    <section className="card wide">
      <h1>Dashboard RRHH</h1>
      <p>Datos agregados. No incluye conversaciones privadas.</p>
      <table>
        <thead><tr><th>Equipo</th><th>WBS medio</th><th>Estres medio</th><th>Participacion</th><th>Alertas</th></tr></thead>
        <tbody>
          {data.teams.map((team) => (
            <tr key={team.team_name}>
              <td>{team.team_name}</td>
              <td>{team.average_wbs ?? 'Sin datos'}</td>
              <td>{team.average_stress ?? 'Sin datos'}</td>
              <td>{team.responses}/{team.employees}</td>
              <td>{team.fatigue_alerts ?? 0}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="result">Uso EAP: {data.eap_referrals} derivaciones</p>
    </section>
  );
}
