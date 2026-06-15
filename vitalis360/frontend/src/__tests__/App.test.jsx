import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import App from '../App.jsx';

describe('App login demo', () => {
  it('permite entrar como empleado especifico', async () => {
    localStorage.clear();
    global.fetch = vi.fn((url, options) => {
      if (url.includes('/api/auth/demo-users')) {
        return Promise.resolve({ ok: true, json: () => Promise.resolve({ users: [
          { id: 2, name: 'Laura', role: 'employee', team_name: 'Operaciones' },
          { id: 11, name: 'Carmen', role: 'hr', team_name: 'Comercial' }
        ] }) });
      }
      if (url.includes('/api/auth/demo-login')) {
        expect(JSON.parse(options.body)).toEqual({ user_id: 2 });
        return Promise.resolve({ ok: true, json: () => Promise.resolve({ user: { id: 2, name: 'Laura', role: 'employee', team_name: 'Operaciones' } }) });
      }
    });

    render(<App />);
    await waitFor(() => expect(screen.getByText('Laura')).toBeInTheDocument());
    fireEvent.click(screen.getByText('Laura'));
    await waitFor(() => expect(screen.getByText(/Laura · Empleado/)).toBeInTheDocument());
  });
});
