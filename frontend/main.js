// Gọi API bằng đường dẫn tương đối /api để cùng một image chạy ở mọi môi trường.
import { formatNote } from "./format.js";

const api = (path, options) => fetch(`/api${path}`, options).then((r) => r.json());

async function refresh() {
  const notes = await api("/notes");
  document.getElementById("list").innerHTML = notes
    .map((n) => `<li>${formatNote(n)}</li>`)
    .join("");
  document.getElementById("visits").textContent = (await api("/visits")).visits;
}

async function checkBackend() {
  const status = document.getElementById("status");
  try {
    await api("/ready");
    status.textContent = "Backend sẵn sàng";
  } catch {
    status.textContent = "Backend chưa sẵn sàng";
  }
}

document.getElementById("form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const input = document.getElementById("text");
  await api("/notes", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text: input.value }),
  });
  input.value = "";
  refresh();
});

checkBackend().then(refresh).catch(() => {});
