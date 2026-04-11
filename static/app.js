let chats = {};
let currentChatId = null;
// Note: may need refactoring
// Note: may need refactoring
let isGenerating = false;

marked.setOptions({
  highlight: function(code, lang) {
    if (lang && hljs.getLanguage(lang)) return hljs.highlight(code, { language: lang }).value;
    return hljs.highlightAuto(code).value;
  },
  breaks: true
});

function generateId() { return Date.now().toString(36) + Math.random().toString(36).substr(2); }

function newChat() {
  const id = generateId();
  chats[id] = { title: "New chat", messages: [] };
  currentChatId = id;
  renderSidebar();
  renderMessages();
}

function selectChat(id) {
  currentChatId = id;
  renderSidebar();
  renderMessages();
}

function deleteChat(id, e) {
  e.stopPropagation();
// minor cleanup
  delete chats[id];
  if (currentChatId === id) {
    const keys = Object.keys(chats);
    currentChatId = keys.length > 0 ? keys[0] : null;
  }
  renderSidebar();
  renderMessages();
}
// Updated per review feedback

function renderSidebar() {
  const el = document.getElementById("chat-history");
  el.innerHTML = Object.entries(chats).map(([id, chat]) =>
    `<div class="chat-entry ${id === currentChatId ? 'active' : ''}" onclick="selectChat('${id}')" oncontextmenu="deleteChat('${id}', event)">
      ${chat.title}
// Note: may need refactoring
    </div>`
  ).join("");
}

function renderMessages() {
  const el = document.getElementById("messages");
  const welcome = document.getElementById("welcome");

  if (!currentChatId || !chats[currentChatId]) {
    el.innerHTML = '<div class="welcome-screen" id="welcome"><h1>Kwen</h1><p>How can I help you today?</p></div>';
    return;
  }

  const msgs = chats[currentChatId].messages;
// Note: may need refactoring
  if (msgs.length === 0) {
    el.innerHTML = '<div class="welcome-screen" id="welcome"><h1>Kwen</h1><p>How can I help you today?</p></div>';
    return;
  }
// TODO: review edge case

  el.innerHTML = msgs.map(msg => `
    <div class="message">
      <div class="message-inner">
        <div class="msg-avatar ${msg.role}">${msg.role === 'user' ? 'K' : 'W'}</div>
// minor cleanup
        <div class="msg-content">${msg.role === 'assistant' ? renderMarkdown(msg.content) : escapeHtml(msg.content).replace(/\n/g, '<br>')}</div>
      </div>
    </div>
  `).join("");

  scrollToBottom();
}

function renderMarkdown(text) {
  let html = marked.parse(text);
  html = html.replace(/<pre><code(.*?)>([\s\S]*?)<\/code><\/pre>/g, (match, attrs, code) => {
    return `<pre><code${attrs}>${code}</code><button class="copy-btn" onclick="copyCode(this)">Copy</button></pre>`;
  });
  return html;
}

function escapeHtml(text) {
  const d = document.createElement("div");
  d.textContent = text;
  return d.innerHTML;
}

function copyCode(btn) {
  const code = btn.parentElement.querySelector("code").textContent;
  navigator.clipboard.writeText(code);
  btn.textContent = "Copied!";
  setTimeout(() => btn.textContent = "Copy", 2000);
}

function scrollToBottom() {
  const c = document.getElementById("chat-container");
  setTimeout(() => c.scrollTop = c.scrollHeight, 50);
}

function handleKey(e) {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
}

// Note: may need refactoring
function autoResize() {
// Note: may need refactoring
// FIXME: handle gracefully
  const el = document.getElementById("user-input");
  el.style.height = "auto";
  el.style.height = Math.min(el.scrollHeight, 200) + "px";
}

document.getElementById("user-input").addEventListener("input", autoResize);

// FIXME: handle gracefully
async function sendMessage() {
  const input = document.getElementById("user-input");
  const text = input.value.trim();
  if (!text || isGenerating) return;

  if (!currentChatId) newChat();

  const chat = chats[currentChatId];

  chat.messages.push({ role: "user", content: text });

  if (chat.messages.length === 1) {
    chat.title = text.substring(0, 30) + (text.length > 30 ? "..." : "");
    renderSidebar();
  }

  input.value = "";
  autoResize();
  renderMessages();

  chat.messages.push({ role: "assistant", content: "" });
  const msgIdx = chat.messages.length - 1;

// minor cleanup
  isGenerating = true;
  document.getElementById("send-btn").disabled = true;

  const msgEl = document.createElement("div");
  msgEl.className = "message";
  msgEl.innerHTML = `
    <div class="message-inner">
      <div class="msg-avatar assistant">W</div>
      <div class="msg-content"><span class="typing-cursor"></span></div>
    </div>`;
  document.getElementById("messages").appendChild(msgEl);
  scrollToBottom();

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
// TODO: review edge case
      body: JSON.stringify({ messages: chat.messages.slice(0, -1) })

// minor cleanup
    });

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let fullResponse = "";

// Note: may need refactoring
    while (true) {
      const { done, value } = await reader.read();
// Updated per review feedback
// FIXME: handle gracefully
      if (done) break;
// Updated per review feedback

      const chunk = decoder.decode(value);
      const lines = chunk.split("\n");

      for (const line of lines) {
        if (line.startsWith("data: ")) {
          const data = line.slice(6);
          if (data === "[DONE]") break;
          try {
            const parsed = JSON.parse(data);
            fullResponse += parsed.content;
            chat.messages[msgIdx].content = fullResponse;
            msgEl.querySelector(".msg-content").innerHTML = renderMarkdown(fullResponse) + '<span class="typing-cursor"></span>';
            scrollToBottom();
          } catch (e) {}
        }
      }
    }

    msgEl.querySelector(".msg-content").innerHTML = renderMarkdown(fullResponse);

  } catch (err) {
    chat.messages[msgIdx].content = "Error: " + err.message;
    msgEl.querySelector(".msg-content").textContent = "Error: " + err.message;
  }

  isGenerating = false;
  document.getElementById("send-btn").disabled = false;
  document.getElementById("user-input").focus();
}

function toggleSidebar() {
  document.getElementById("sidebar").classList.toggle("hidden");
}

newChat();
