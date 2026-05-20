export default function LanguageChips({ languages, current, onChange }) {
  if (!languages || languages.length === 0) return null;

  // Show at most 6, with "+N more" if overflow
  const visible = languages.slice(0, 6);
  const overflow = languages.length - 6;

  return (
    <div className="language-chips">
      {visible.map((lang) => (
        <button
          key={lang.code}
          className={`chip ${lang.code === current ? "active" : ""}`}
          onClick={() => onChange(lang.code)}
          title={`${lang.name}${lang.generated ? " (auto-generated)" : ""}`}
        >
          {lang.name}
        </button>
      ))}
      {overflow > 0 && (
        <span className="chip overflow">+{overflow} more</span>
      )}
    </div>
  );
}
