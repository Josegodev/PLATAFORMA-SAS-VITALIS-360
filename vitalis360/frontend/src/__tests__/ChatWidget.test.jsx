import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { ChatWidget } from '../components/ChatWidget.jsx';

describe('ChatWidget', () => {
  it('muestra respuesta del bot', async () => {
    global.fetch = vi.fn(() => Promise.resolve({ ok: true, json: () => Promise.resolve({ reply: 'Respuesta EAP' }) }));
    render(<ChatWidget user={{ id: 1 }} />);
    fireEvent.change(screen.getByLabelText('Mensaje'), { target: { value: 'Necesito ayuda' } });
    fireEvent.click(screen.getByText('Enviar'));
    await waitFor(() => expect(screen.getByText(/Respuesta EAP/)).toBeInTheDocument());
  });
});
