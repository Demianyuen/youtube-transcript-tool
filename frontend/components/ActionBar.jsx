import { useState } from "react";
import { getExportUrl } from "../lib/api";

function segmentsToText(segments) {
  return segments.map((s) => s.text).join(" ");
}

export default function ActionBar({ videoId, transcript, currentLang }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    const text = segmentsToText(transcript);
    await navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const formats = [
    { label: "TXT", ext: "txt" },
    { label: "SRT", ext: "srt" },
    { label: "JSON", ext: "json" },
  ];

  return (
    <div className="action-bar">
      <button className="action primary" onClick={handleCopy}>
        {copied ? "Copied!" : "Copy Text"}
      </button>
      {formats.map((f) => (
        <a
          key={f.ext}
          href={getExportUrl(videoId, f.ext, currentLang)}
          className="action"
          download
        >
          Download {f.label}
        </a>
      ))}
    </div>
  );
}
