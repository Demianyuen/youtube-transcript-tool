/**
 * Extract YouTube video ID from various URL formats.
 * Returns null if input doesn't match any known pattern.
 */
export function extractVideoId(input) {
  if (typeof input !== "string") return null;

  const trimmed = input.trim();
  if (!trimmed) return null;

  // Raw video ID: exactly 11 chars of alphanumeric, underscore, or hyphen
  const rawIdMatch = trimmed.match(/^[A-Za-z0-9_-]{11}$/);
  if (rawIdMatch) return rawIdMatch[0];

  // Standard watch URL: youtube.com/watch?v=VIDEO_ID
  const watchMatch = trimmed.match(
    /(?:https?:\/\/)?(?:www\.)?youtube\.com\/watch\?v=([A-Za-z0-9_-]{11})/
  );
  if (watchMatch) return watchMatch[1];

  // Short link: youtu.be/VIDEO_ID
  const shortMatch = trimmed.match(
    /(?:https?:\/\/)?youtu\.be\/([A-Za-z0-9_-]{11})/
  );
  if (shortMatch) return shortMatch[1];

  // Embed URL: youtube.com/embed/VIDEO_ID
  const embedMatch = trimmed.match(
    /(?:https?:\/\/)?(?:www\.)?youtube\.com\/embed\/([A-Za-z0-9_-]{11})/
  );
  if (embedMatch) return embedMatch[1];

  // Shorts URL: youtube.com/shorts/VIDEO_ID
  const shortsMatch = trimmed.match(
    /(?:https?:\/\/)?(?:www\.)?youtube\.com\/shorts\/([A-Za-z0-9_-]{11})/
  );
  if (shortsMatch) return shortsMatch[1];

  return null;
}
