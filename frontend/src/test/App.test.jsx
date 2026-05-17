import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import App from '../App.jsx';

const sampleFlight = {
  flight_id: 'f1',
  airline: 'SkyJet',
  origin: 'JFK',
  destination: 'LAX',
  departure: '2026-06-01T12:00:00',
  arrival: '2026-06-01T18:00:00',
  price_usd: 299,
  seats_available: 10,
};

beforeEach(() => {
  global.fetch = vi.fn((url, opts) => {
    if (url.endsWith('/health')) {
      return Promise.resolve({
        ok: true,
        text: () => Promise.resolve(JSON.stringify({ status: 'ok', version: '1.0.0' })),
      });
    }
    if (url.includes('/flights')) {
      return Promise.resolve({
        ok: true,
        text: () => Promise.resolve(JSON.stringify([sampleFlight])),
      });
    }
    if (url.endsWith('/reservations') && (!opts || opts.method !== 'POST')) {
      return Promise.resolve({
        ok: true,
        text: () => Promise.resolve(JSON.stringify([])),
      });
    }
    return Promise.resolve({
      ok: true,
      text: () => Promise.resolve(JSON.stringify({})),
    });
  });
});

describe('App', () => {
  it('renders the header and flight row', async () => {
    render(<App />);
    expect(screen.getByText(/maneeshonline/i)).toBeInTheDocument();
    await waitFor(() => {
      expect(screen.getByText('SkyJet')).toBeInTheDocument();
    });
    expect(screen.getByText('JFK → LAX')).toBeInTheDocument();
  });
});
