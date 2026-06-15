import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { SurveyForm } from '../components/SurveyForm.jsx';

describe('SurveyForm', () => {
  it('envia encuesta semanal', async () => {
    global.fetch = vi.fn(() => Promise.resolve({ ok: true, json: () => Promise.resolve({ wbs: 80, fatigue_alert: false }) }));
    const onResult = vi.fn();
    render(<SurveyForm user={{ id: 1 }} onResult={onResult} />);
    fireEvent.click(screen.getByText('Enviar encuesta'));
    await waitFor(() => expect(onResult).toHaveBeenCalledWith({ wbs: 80, fatigue_alert: false }));
  });
});
