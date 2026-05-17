function formatDateTime(s) {
  try {
    return new Date(s).toLocaleString();
  } catch {
    return s;
  }
}

export default function FlightList({ flights, loading, onSelect, selectedId }) {
  if (loading) return <p>Loading flights…</p>;
  if (!flights.length) return <p>No flights match your search.</p>;
  return (
    <table className="table">
      <thead>
        <tr>
          <th>Airline</th>
          <th>Route</th>
          <th>Departure</th>
          <th>Arrival</th>
          <th>Price</th>
          <th>Seats</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        {flights.map((f) => (
          <tr key={f.flight_id} className={f.flight_id === selectedId ? 'selected' : ''}>
            <td>{f.airline}</td>
            <td>{f.origin} → {f.destination}</td>
            <td>{formatDateTime(f.departure)}</td>
            <td>{formatDateTime(f.arrival)}</td>
            <td>${f.price_usd.toFixed(2)}</td>
            <td>{f.seats_available}</td>
            <td>
              <button
                type="button"
                disabled={f.seats_available === 0}
                onClick={() => onSelect(f)}
              >
                {f.seats_available === 0 ? 'Full' : 'Book'}
              </button>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
