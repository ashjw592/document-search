const statusEl = document.getElementById("status");
const formEl = document.getElementById("search-form");
const resultsEl = document.getElementById("results");

function escapeHtml(text) {
  const div = document.createElement("div");
  div.innerText = text;
  return div.innerHTML;
}

async function loadStatus() {
  try {
    const response = await fetch("/status");
    if (!response.ok) throw new Error("Failed to fetch status.");
    const data = await response.json();
    statusEl.textContent = data.ready
      ? `Ready: ${data.indexed_chunks} chunks indexed`
      : "Not ready: ingest documents first";
    statusEl.classList.toggle("not-ready", !data.ready);
  } catch (error) {
    statusEl.textContent = `Status error: ${error.message}`;
    statusEl.classList.add("not-ready");
  }
}

function renderResults(items) {
  if (!items.length) {
    resultsEl.innerHTML = '<p class="empty">No results found.</p>';
    return;
  }

  resultsEl.innerHTML = items
    .map(
      (item) => `
      <article class="result-card">
        <div class="result-meta">
          <span class="score">${item.score}%</span>
          <span>${escapeHtml(item.source)} · chunk ${item.chunk}</span>
        </div>
        <p>${escapeHtml(item.text)}</p>
      </article>
    `
    )
    .join("");
}

formEl.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(formEl);
  const query = String(formData.get("query") || "").trim();
  const limit = Number(formData.get("limit") || 5);

  if (!query) return;

  resultsEl.innerHTML = '<p class="empty">Searching...</p>';

  try {
    const params = new URLSearchParams({ q: query, n: String(limit) });
    const response = await fetch(`/search?${params.toString()}`);
    if (!response.ok) throw new Error("Search request failed.");
    const data = await response.json();
    renderResults(data.results || []);
  } catch (error) {
    resultsEl.innerHTML = `<p class="error">${escapeHtml(error.message)}</p>`;
  }
});

loadStatus();
