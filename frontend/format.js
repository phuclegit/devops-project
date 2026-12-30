// format.js
export function formatNote(note) {
  const safe = String(note.text)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
  return `#${note.id}: ${safe}`;
}
