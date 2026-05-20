export default function ErrorMessage({ error }) {
  if (!error) return null;

  const message =
    typeof error === "string"
      ? error
      : error.message || "Something went wrong. Please try again.";

  const availableLangs = error.available_languages || [];

  return (
    <div className="error-message">
      <p>{message}</p>
      {availableLangs.length > 0 && (
        <p className="error-hint">
          Available languages: {availableLangs.join(", ")}
        </p>
      )}
    </div>
  );
}
