import { useEffect, useState } from 'react';
import { api } from './api.js';
import FlightSearch from './components/FlightSearch.jsx';
import FlightList from './components/FlightList.jsx';
import BookingForm from './components/BookingForm.jsx';
import ReservationList from './components/ReservationList.jsx';

export default function App() {
  const [flights, setFlights] = useState([]);
  const [reservations, setReservations] = useState([]);
  const [selectedFlight, setSelectedFlight] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  const [healthVersion, setHealthVersion] = useState(null);

  async function refreshFlights(filters = {}) {
    setLoading(true);
    setError(null);
    try {
      setFlights(await api.listFlights(filters));
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  async function refreshReservations() {
    try {
      setReservations(await api.listReservations());
    } catch (e) {
      setError(e.message);
    }
  }

  useEffect(() => {
    api.health().then((h) => setHealthVersion(h.version)).catch(() => {});
    refreshFlights();
    refreshReservations();
  }, []);

  async function onBook(payload) {
    setError(null);
    try {
      await api.createReservation(payload);
      setSelectedFlight(null);
      await Promise.all([refreshFlights(), refreshReservations()]);
    } catch (e) {
      setError(e.message);
    }
  }

  async function onCancel(id) {
    setError(null);
    try {
      await api.cancelReservation(id);
      await Promise.all([refreshFlights(), refreshReservations()]);
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div className="app">
      <header>
        <h1>maneeshonline · Flight Reservations</h1>
        {healthVersion && <span className="badge">API v{healthVersion}</span>}
      </header>

      {error && <div className="error" role="alert">{error}</div>}

      <section>
        <h2>Search flights</h2>
        <FlightSearch onSearch={refreshFlights} />
        <FlightList
          flights={flights}
          loading={loading}
          onSelect={setSelectedFlight}
          selectedId={selectedFlight?.flight_id}
        />
      </section>

      {selectedFlight && (
        <section>
          <h2>Book {selectedFlight.airline}: {selectedFlight.origin} → {selectedFlight.destination}</h2>
          <BookingForm
            flight={selectedFlight}
            onCancel={() => setSelectedFlight(null)}
            onSubmit={onBook}
          />
        </section>
      )}

      <section>
        <h2>My reservations</h2>
        <ReservationList
          reservations={reservations}
          flights={flights}
          onCancel={onCancel}
        />
      </section>

      <footer>
        <small>Built with FastAPI on AWS Lambda · Deployed via GitHub Actions</small>
      </footer>
    </div>
  );
}
