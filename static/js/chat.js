document.addEventListener("DOMContentLoaded", () => {
  const chatMessages = document.getElementById("chatMessages");
  const chatInput = document.getElementById("chatInput");
  const sendBtn = document.getElementById("sendBtn");
  const micBtn = document.getElementById("micBtn");
  const charCounter = document.getElementById("charCounter");
  const quickRepliesContainer = document.getElementById("quickReplies");
  const typingIndicator = document.getElementById("typingIndicator");
  const restartBtn = document.getElementById("restartBtn");
  const langSelect = document.getElementById("langSelect");

  const MAX_CHARS = 300;
  let currentLanguage = "en";

  // Check language selection
  langSelect.addEventListener("change", (e) => {
    currentLanguage = e.target.value;
  });

  // Character counter (FR-2)
  chatInput.addEventListener("input", () => {
    const len = chatInput.value.length;
    charCounter.textContent = `${len}/${MAX_CHARS}`;
    if (len > MAX_CHARS) {
      chatInput.value = chatInput.value.substring(0, MAX_CHARS);
      charCounter.textContent = `${MAX_CHARS}/${MAX_CHARS}`;
    }
  });

  // Enter key sends message
  chatInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  sendBtn.addEventListener("click", () => {
    sendMessage();
  });

  // Restart chat (FR-5)
  restartBtn.addEventListener("click", async () => {
    if (confirm("Are you sure you want to restart this conversation? Context memory will be cleared.")) {
      try {
        await fetch("/api/restart", { method: "POST" });
      } catch (err) {
        console.error("Error restarting session:", err);
      }
      chatMessages.innerHTML = "";
      renderWelcomeMessage();
    }
  });

  // Voice input recognition (FR-12 Could)
  let recognition = null;
  if ("webkitSpeechRecognition" in window || "SpeechRecognition" in window) {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;

    recognition.onstart = () => {
      micBtn.classList.add("listening");
      micBtn.title = "Listening... Speak now";
    };

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      chatInput.value = transcript;
      charCounter.textContent = `${transcript.length}/${MAX_CHARS}`;
      sendMessage();
    };

    recognition.onerror = (event) => {
      console.warn("Speech recognition error:", event.error);
      micBtn.classList.remove("listening");
    };

    recognition.onend = () => {
      micBtn.classList.remove("listening");
      micBtn.title = "Click to speak";
    };

    micBtn.addEventListener("click", () => {
      if (micBtn.classList.contains("listening")) {
        recognition.stop();
      } else {
        // Set speech language based on selection
        if (currentLanguage === "hi") recognition.lang = "hi-IN";
        else recognition.lang = "en-IN";
        recognition.start();
      }
    });
  } else {
    micBtn.style.display = "none"; // Hide if speech recognition not supported in browser
  }

  function getFormattedTime() {
    const now = new Date();
    return now.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  }

  function appendUserMessage(text) {
    const row = document.createElement("div");
    row.className = "message-row user-row";

    row.innerHTML = `
      <div class="avatar user-avatar">👤</div>
      <div class="bubble-container">
        <div class="message-bubble">${escapeHtml(text)}</div>
        <div class="bubble-meta">
          <span>${getFormattedTime()}</span>
        </div>
      </div>
    `;

    chatMessages.appendChild(row);
    scrollToBottom();
  }

  function appendBotMessage(data) {
    const row = document.createElement("div");
    row.className = "message-row bot-row";

    const chatLogId = data.chat_log_id;
    const intentBadge = data.intent && data.intent !== "fallback" 
      ? `<span class="intent-badge">${data.intent}</span>` 
      : "";

    row.innerHTML = `
      <div class="avatar bot-avatar">🎓</div>
      <div class="bubble-container">
        <div class="message-bubble">${formatReply(data.reply)}</div>
        <div class="bubble-meta">
          <span>${getFormattedTime()}</span>
          ${intentBadge}
          ${chatLogId ? `
            <div class="feedback-actions" data-log-id="${chatLogId}">
              <button class="btn-feedback" title="Helpful" onclick="submitFeedback(${chatLogId}, 1, this)">👍</button>
              <button class="btn-feedback" title="Not helpful" onclick="submitFeedback(${chatLogId}, -1, this)">👎</button>
            </div>
          ` : ""}
        </div>
      </div>
    `;

    chatMessages.appendChild(row);
    scrollToBottom();

    // Update quick reply chips
    if (data.quick_replies && data.quick_replies.length > 0) {
      renderQuickReplies(data.quick_replies);
    }
  }

  function renderQuickReplies(replies) {
    quickRepliesContainer.innerHTML = "";
    replies.forEach((chipText) => {
      const btn = document.createElement("button");
      btn.className = "chip-btn";
      btn.textContent = chipText;
      btn.addEventListener("click", () => {
        chatInput.value = chipText;
        sendMessage();
      });
      quickRepliesContainer.appendChild(btn);
    });
  }

  async function sendMessage() {
    const text = chatInput.value.trim();
    if (!text) return;

    appendUserMessage(text);
    chatInput.value = "";
    charCounter.textContent = `0/${MAX_CHARS}`;
    sendBtn.disabled = true;

    // Show typing indicator (FR-3)
    showTypingIndicator();

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: text,
          language: currentLanguage
        })
      });

      const data = await response.json();
      hideTypingIndicator();
      appendBotMessage(data);
    } catch (err) {
      hideTypingIndicator();
      appendBotMessage({
        reply: "Sorry, I am having trouble connecting to the server. Please check your connection or contact the admission office directly.",
        intent: "error",
        quick_replies: ["Try Again", "Contact Details"]
      });
    } finally {
      sendBtn.disabled = false;
      chatInput.focus();
    }
  }

  function showTypingIndicator() {
    typingIndicator.style.display = "flex";
    chatMessages.appendChild(typingIndicator);
    scrollToBottom();
  }

  function hideTypingIndicator() {
    typingIndicator.style.display = "none";
  }

  function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }

  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  function formatReply(text) {
    if (!text) return "";
    let safe = escapeHtml(text);
    // Convert newlines to br
    safe = safe.replace(/\n/g, "<br>");
    // Bold bullet points or key labels
    safe = safe.replace(/(📞|✉️|🏢|🕒|•)/g, "<strong>$1</strong>");
    return safe;
  }

  function renderWelcomeMessage() {
    appendBotMessage({
      reply: "Welcome to CampusIQ! 👋 I am your 24/7 college admission assistant. Ask me anything about courses, fees, scholarships, hostel facilities, or admission procedures.",
      intent: "welcome",
      quick_replies: [
        "Courses Offered", "BCA Fee", "Eligibility Criteria", 
        "Admission Dates", "Scholarships", "Hostel Facilities", "Placements", "Contact Office"
      ]
    });
  }

  // Global feedback handler
  window.submitFeedback = async function(chatLogId, rating, btn) {
    const parent = btn.closest(".feedback-actions");
    const buttons = parent.querySelectorAll(".btn-feedback");
    
    try {
      const res = await fetch("/api/feedback", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ chat_log_id: chatLogId, rating: rating })
      });
      if (res.ok) {
        buttons.forEach(b => b.disabled = true);
        if (rating === 1) {
          btn.classList.add("active-up");
        } else {
          btn.classList.add("active-down");
        }
      }
    } catch (err) {
      console.error("Feedback submission error:", err);
    }
  };

  // Initial welcome message
  renderWelcomeMessage();
});
