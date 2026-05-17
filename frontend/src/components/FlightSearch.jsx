import { useState } from 'react';

export default function FlightSearch({ onSearch }) {
  const [origin, setOrigin] = useState('');
  const [destination, setDestination] = useState('');

  function submit(e) {
    e.preventDefault();
    onSearch({ origin: origin.trim(), destination: destination.trim() });
  }

  return (
    <form onSubmit={submit} className="search">
      <label>
        Origin
        <input
          value={origin}
          onChange={(e) => setOrigin(e.target.value.toUpperCase().slice(0, 3))}
          placeholder="JFK"
          maxLength={3}
          aria-label="origin airport"
        />
      </label>
      <label>
        Destination
        <input
          value={destination}
          onChange={(e) => setDestination(e.target.value.toUpperCase().slice(0, 3))}
          placeholder="LAX"
          maxLength={3}
          aria-label="destination airport"
        />
      </label>
      <button type="submit">Search</button>
      <button
        type="button"
        onClick={() => {
          setOrigin('');
          setDestination('');
          onSearch({});
        }}
      >
        Reset
      </button>
    </form>
  );
}
