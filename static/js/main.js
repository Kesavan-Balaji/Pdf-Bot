// --- Elements ---
const chatInput = document.getElementById("chat-input");
const sendBtn = document.getElementById("send-trigger");
const summaryArea = document.querySelector(".content-area");
const fileInput = document.getElementById("pdf-input");
const statusText = document.querySelector(".status-text");

// --- 1. Handling PDF Uploads ---
fileInput.addEventListener("change", async (e) => {
  const file = e.target.files[0];
  if (!file) return;

  statusText.innerText = "Processing PDF with Gemini...";
  const formData = new FormData();
  formData.append("file", file);

  try {
    const response = await fetch("/upload", { method: "POST", body: formData });
    const data = await response.json();

    if (data.summary) {
      summaryArea.innerHTML = `
                <article class="summary-card animate-in">
                    <h2>Analysis: ${data.filename}</h2>
                    <div class="markdown-body">${data.summary.replace(/\n/g, "<br>")}</div>
                </article>`;
      statusText.innerText = "Ready: " + data.filename;
    }
  } catch (err) {
    statusText.innerText = "Error uploading file.";
    console.error(err);
  }
});

// --- 2. Handling Chat ---
async function handleChat() {
  const query = chatInput.value.trim();
  if (!query) return;

  // Show User Message
  const userMsg = document.createElement("div");
  userMsg.className = "chat-bubble user";
  userMsg.innerText = query;
  summaryArea.appendChild(userMsg);

  chatInput.value = "";
  statusText.innerText = "Gemini is thinking...";

  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query: query }),
    });
    const data = await response.json();

    // Show AI Response
    const aiMsg = document.createElement("div");
    aiMsg.className = "chat-bubble ai";
    aiMsg.innerHTML = data.response;
    summaryArea.appendChild(aiMsg);

    // Auto-scroll to bottom
    summaryArea.scrollTop = summaryArea.scrollHeight;
    statusText.innerText = "Model Ready";
  } catch (err) {
    statusText.innerText = "Chat Error.";
  }
}

sendBtn.addEventListener("click", handleChat);
chatInput.addEventListener("keypress", (e) => {
  if (e.key === "Enter") handleChat();
});
