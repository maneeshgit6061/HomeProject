export default function ReservationList({ reservations, flights, onCancel }) {
  if (!reservations.length) return <p>No reservations yet.</p>;
  const flightById = Object.fromEntries(flights.map((f) => [f.flight_id, f]));

  return (
    <table className="table">
      <thead>
        <tr>
          <th>Passenger</th>
          <th>Route</th>
          <th>Seats</th>
          <th>Total</th>
          <th>Status</th>
          <th>Confirmation</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        {reservations.map((r) => {
          const f = flightById[r.flight_id];
          return (
            <tr key={r.reservation_id}>
              <td>{r.passenger_name}</td>
              <td>{f ? `${f.origin} → ${f.destination}` : r.flight_id}</td>
              <td>{r.seats}</td>
              <td>${r.total_price_usd.toFixed(2)}</td>
              <td>{r.status}</td>
              <td><code>{r.reservation_id.slice(0, 8)}</code></td>
              <td>
                {r.status === 'CONFIRMED' && (
                  <button type="button" onClick={() => onCancel(r.reservation_id)}>
                    Cancel
                  </button>
                )}
              </td>
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}
