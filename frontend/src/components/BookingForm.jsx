import { useState } from 'react';

export default function BookingForm({ flight, onSubmit, onCancel }) {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [seats, setSeats] = useState(1);
  const [submitting, setSubmitting] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setSubmitting(true);
    try {
      await onSubmit({
        flight_id: flight.flight_id,
        passenger_name: name.trim(),
        passenger_email: email.trim(),
        seats: Number(seats),
      });
      setName('');
      setEmail('');
      setSeats(1);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={submit} className="booking">
      <p>Total: <strong>${(flight.price_usd * seats).toFixed(2)}</strong></p>
      <label>
        Passenger name
        <input
          required
          value={name}
          onChange={(e) => setName(e.target.value)}
          maxLength={128}
        />
      </label>
      <label>
        Email
        <input
          required
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />
      </label>
      <label>
        Seats
        <input
          type="number"
          min={1}
          max={Math.min(9, flight.seats_available)}
          value={seats}
          onChange={(e) => setSeats(e.target.value)}
        />
      </label>
      <div className="actions">
        <button type="submit" disabled={submitting}>
          {submitting ? 'Booking…' : 'Confirm booking'}
        </button>
        <button type="button" onClick={onCancel}>
          Cancel
        </button>
      </div>
    </form>
  );
}
