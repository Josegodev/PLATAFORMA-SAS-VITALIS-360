import { useEffect, useState } from 'react';
import { api } from './api/client.js';
import { AuditConsole } from './components/AuditConsole.jsx';
import { ChatWidget } from './components/ChatWidget.jsx';
import { HRDashboard } from './components/HRDashboard.jsx';
import { SurveyForm } from './components/SurveyForm.jsx';

export default function App() {
  const [user, setUser] = useState(() => JSON.parse(localStorage.getItem('vitalis_user') || 'null'));
  const [view, setView] = useState(user?.role === 'hr' ? 'dashboard' : 'employee');
  const [error, setError] = useState('');

  useEffect(() => {
    if (user) localStorage.setItem('vitalis_user', JSON.stringify(user));
  }, [user]);

  async function login(payload) {
    setError('');
    try {
      const data = await api('/api/auth/demo-login', {
        method: 'POST',
        body: JSON.stringify(payload)
      });
      setUser(data.user);
      setView(data.user.role === 'hr' ? 'dashboard' : 'employee');
    } catch (err) {
      setError(err.message);
    }
  }

  function logout() {
    localStorage.removeItem('vitalis_user');
    setUser(null);
    setView('employee');
  }

  if (!user) {
    return <Landing onLogin={login} error={error} />;
  }

  return (
    <main className="shell">
      <header className="topbar">
        <div>
          <strong>Vitalis 360</strong>
          <span>{user.name} · {user.role === 'hr' ? 'RRHH' : 'Empleado'}</span>
        </div>
        <nav>
          {user.role === 'employee' && <button onClick={() => setView('employee')}>Panel empleado</button>}
          {user.role === 'hr' && <button onClick={() => setView('dashboard')}>Dashboard</button>}
          {user.role === 'hr' && <button onClick={() => setView('audit')}>Auditoria</button>}
          <button onClick={logout}>Salir</button>
        </nav>
      </header>

      {view === 'employee' && user.role === 'employee' && <EmployeePanel user={user} />}
      {view === 'dashboard' && user.role === 'hr' && <HRDashboard user={user} />}
      {view === 'audit' && user.role === 'hr' && <AuditConsole user={user} />}
    </main>
  );
}

function Landing({ onLogin, error }) {
  const [users, setUsers] = useState([]);

  useEffect(() => {
    api('/api/auth/demo-users').then((data) => setUsers(data.users)).catch(() => setUsers([]));
  }, []);

  const hrUsers = users.filter((user) => user.role === 'hr');
  const employeesByTeam = users
    .filter((user) => user.role === 'employee')
    .reduce((groups, user) => {
      const team = user.team_name || 'Sin equipo';
      return { ...groups, [team]: [...(groups[team] || []), user] };
    }, {});

  return (
    <main className="landing">
      <section className="hero">
        <p className="eyebrow">MVP auditable en entorno local</p>
        <h1>Bienestar laboral medible, privado y accionable.</h1>
        <p>Vitalis 360 permite medir bienestar semanal, detectar fatiga agregada y activar apoyo EAP sin exponer conversaciones privadas a RRHH.</p>
        <div className="login-card" aria-label="Login demo">
          <h2>Login demo</h2>
          {hrUsers.map((user) => <button key={user.id} onClick={() => onLogin({ user_id: user.id })}>Entrar como {user.name} RRHH</button>)}
          {!users.length && <button onClick={() => onLogin({ profile: 'hr' })}>Entrar como Carmen RRHH</button>}
          {error && <p className="error">{error}</p>}
        </div>
        <div className="employee-login" aria-label="Login empleados demo">
          <h2>Empleados demo</h2>
          {!users.length && <button onClick={() => onLogin({ profile: 'employee' })}>Entrar como Juan empleado</button>}
          {Object.entries(employeesByTeam).map(([team, employees]) => (
            <section key={team}>
              <h3>{team}</h3>
              <div>
                {employees.map((employee) => (
                  <button key={employee.id} onClick={() => onLogin({ user_id: employee.id })}>{employee.name}</button>
                ))}
              </div>
            </section>
          ))}
        </div>
      </section>
    </main>
  );
}

function EmployeePanel({ user }) {
  const [surveyResult, setSurveyResult] = useState(null);
  const [referral, setReferral] = useState(null);

  async function requestReferral() {
    const data = await api('/api/eap/referrals', {
      method: 'POST',
      body: JSON.stringify({ user_id: user.id, reason: 'Solicitud voluntaria desde panel empleado' })
    });
    setReferral(data);
  }

  return (
    <section className="grid">
      <div className="card wide">
        <h1>Panel empleado</h1>
        <p>Completa la encuesta semanal y usa EAP Vital si necesitas orientacion.</p>
        <SurveyForm user={user} onResult={setSurveyResult} />
        {surveyResult && <p className="result">WBS: {surveyResult.wbs} · Alerta fatiga: {surveyResult.fatigue_alert ? 'Si' : 'No'}</p>}
      </div>
      <div className="card">
        <ChatWidget user={user} />
      </div>
      <div className="card">
        <h2>Derivacion EAP</h2>
        <p>Solicitud confidencial simulada para la demo.</p>
        <button onClick={requestReferral}>Solicitar cita EAP</button>
        {referral && <p className="result">Solicitud #{referral.referral_id}: {referral.status}</p>}
      </div>
    </section>
  );
}
