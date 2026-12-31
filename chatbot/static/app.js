"use strict";

const form = document.getElementById("chat-form");
const questionInput = document.getElementById("question");
const profileSelect = document.getElementById("profile");
const sendButton = document.getElementById("send");
const messages = document.getElementById("messages");

// gemma2 can take about 30 s on a cold start: give up after 90 s.
const REQUEST_TIMEOUT_MS = 90000;

function scrollToBottom() {
  messages.scrollTop = messages.scrollHeight;
}

function addMessage(role) {
  const message = document.createElement("div");
  message.className = "message " + role;
  messages.appendChild(message);
  return message;
}

// SECURITY: textContent displays text as text. Never use innerHTML with
// data from the API or the user: the model's answer is not trusted (XSS).
function addParagraph(parent, text) {
  const paragraph = document.createElement("p");
  paragraph.textContent = text;
  parent.appendChild(paragraph);
  return paragraph;
}

// SECURITY: only http and https links. Rejects "javascript:..." and "data:..." URLs.
function isSafeUrl(url) {
  try {
    const parsed = new URL(url);
    return parsed.protocol === "https:" || parsed.protocol === "http:";
  } catch {
    return false;
  }
}

function addSources(parent, sources) {
  if (sources.length === 0) {
    return;
  }
  const title = document.createElement("p");
  title.className = "sources-title";
  title.textContent = "Sources :";
  parent.appendChild(title);

  const list = document.createElement("ul");
  list.className = "sources";
  for (const source of sources) {
    const item = document.createElement("li");
    let label = `[${source.number}] ${source.source}`;
    if (source.date) {
      label += ` (${source.date})`;
    }
    if (source.url && isSafeUrl(source.url)) {
      const link = document.createElement("a");
      link.href = source.url;
      link.textContent = label;
      link.target = "_blank";
      // SECURITY: the opened page cannot control this page or see where the user came from.
      link.rel = "noopener noreferrer";
      item.appendChild(link);
    } else {
      item.textContent = label;
    }
    list.appendChild(item);
  }
  parent.appendChild(list);
}

function setBusy(busy) {
  sendButton.disabled = busy;
  questionInput.disabled = busy;
  profileSelect.disabled = busy;
}

function startWaiting() {
  const message = addMessage("bot waiting");
  const paragraph = addParagraph(message, "Recherche dans les documents…");
  scrollToBottom();
  const start = Date.now();
  const timer = setInterval(() => {
    const seconds = Math.round((Date.now() - start) / 1000);
    paragraph.textContent = `Recherche dans les documents… ${seconds} s`;
  }, 1000);
  return { message, timer };
}

function stopWaiting(waiting) {
  clearInterval(waiting.timer);
  waiting.message.remove();
}

function errorText(status) {
  if (status === 422) {
    return "Votre question n'est pas valide (vide ou plus de 500 caractères).";
  }
  if (status === 429) {
    return "Trop de questions en peu de temps. Réessayez dans une minute.";
  }
  return "Le serveur a rencontré une erreur. Réessayez plus tard.";
}

async function askQuestion(question, profile) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);
  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, profile }),
      signal: controller.signal,
    });
    if (!response.ok) {
      return { error: errorText(response.status) };
    }
    return await response.json();
  } catch (error) {
    if (error.name === "AbortError") {
      return { error: "La réponse prend trop de temps. Réessayez." };
    }
    return { error: "Impossible de joindre le serveur. Vérifiez qu'il est lancé." };
  } finally {
    clearTimeout(timeout);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = questionInput.value.trim();
  if (question === "") {
    return;
  }
  const profile = profileSelect.value || null;

  addParagraph(addMessage("user"), question);
  questionInput.value = "";
  setBusy(true);
  const waiting = startWaiting();

  const result = await askQuestion(question, profile);

  stopWaiting(waiting);
  if (result.error) {
    addParagraph(addMessage("bot error"), result.error);
  } else {
    const message = addMessage("bot");
    addParagraph(message, result.answer);
    addSources(message, result.sources);
  }
  scrollToBottom();
  setBusy(false);
  questionInput.focus();
});

// Enter sends the question, Shift+Enter adds a new line.
questionInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    form.requestSubmit();
  }
});