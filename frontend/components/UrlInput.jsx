import { useState } from "react";

export default function UrlInput({ onSubmit, loading }) {
  const [value, setValue] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!value.trim() || loading) return;
    onSubmit(value);
  };

  return (
    <form className="url-input" onSubmit={handleSubmit}>
      <input
        type="text"
        value={value}
        onChange={(e) => setValue(e.target.value)}
        placeholder="https://youtube.com/watch?v=..."
        disabled={loading}
        autoFocus
      />
      <button type="submit" disabled={loading || !value.trim()}>
        {loading ? "Loading..." : "Transcribe"}
      </button>
    </form>
  );
}
