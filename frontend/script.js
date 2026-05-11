// Echo — frontend logic
// Talks to the Flask backend at http://localhost:5000

const API_BASE = "http://localhost:5000";

const chat = document.getElementById("chat");
const form = document.getElementById("ticket-form");
const input = document.getElementById("ticket-input");
const historyList = document.getElementById("history-list");

// Add a message bubble to the chat area
function addMessage(text, who = "bot", category = null) {
  const div = document.createElement("div");
  div.className = `message ${who}`;
  div.textContent = text;
  if (category) {
    const badge = document.createElement("div");
    badge.className = "badge";
    badge.textContent = `Department: ${category}`;
    div.appendChild(badge);
  }
  chat.appendChild(div);
  chat.scrollTop = chat.scrollHeight;
}

// Render the ticket history list
function renderHistory(tickets) {
  if (!tickets || tickets.length === 0) {
    historyList.innerHTML = `<li class="empty">No tickets yet.</li>`;
    return;
  }
  historyList.innerHTML = "";
  tickets.forEach((t) => {
    const li = document.createElement("li");
    li.innerHTML = `
      <span class="text">${escapeHtml(t.text)}</span>
      <span class="cat">${escapeHtml(t.category)}</span>
    `;
    historyList.appendChild(li);
  });
}

function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[c]));
}

// Load history from the backend on page load
async function loadHistory() {
  try {
    const res = await fetch(`${API_BASE}/tickets`);
    const data = await res.json();
    renderHistory(data.tickets || []);
  } catch (err) {
    console.warn("Could not load history:", err);
  }
}

// Submit handler
form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if (!text) return;

  addMessage(text, "user");
  input.value = "";
  const submitBtn = form.querySelector("button");
  submitBtn.disabled = true;

  try {
    const res = await fetch(`${API_BASE}/classify`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    });
    const data = await res.json();
    if (data.error) {
      addMessage(`Error: ${data.error}`, "bot");
    } else {
      addMessage(
        `Your request has been classified.`,
        "bot",
        data.category
      );
      loadHistory();
    }
  } catch (err) {
    addMessage(
      "Couldn't reach the server. Make sure the Flask backend is running on port 5000.",
      "bot"
    );
  } finally {
    submitBtn.disabled = false;
    input.focus();
  }
});

loadHistory();
