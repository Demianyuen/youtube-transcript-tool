function formatTime(seconds) {
  const m = Math.floor(seconds / 60);
  const s = Math.floor(seconds % 60);
  return `${m.toString().padStart(2, "0")}:${s.toString().padStart(2, "0")}`;
}

export default function TranscriptView({ segments }) {
  if (!segments || segments.length === 0) {
    return (
      <div className="transcript-view empty">
        No transcript content to display.
      </div>
    );
  }

  return (
    <div className="transcript-view">
      {segments.map((seg, i) => (
        <div key={i} className="segment">
          <span className="timestamp">{formatTime(seg.start)}</span>
          <span className="text">{seg.text}</span>
        </div>
      ))}
    </div>
  );
}
