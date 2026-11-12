document.addEventListener("DOMContentLoaded", () => {
  // DOM Elements
  const chatMessages = document.getElementById("chatMessages");
  const chatInput = document.getElementById("chatInput");
  const sendBtn = document.getElementById("sendBtn");
  const micBtn = document.getElementById("micBtn");
  const charCounter = document.getElementById("charCounter");
  const quickRepliesContainer = document.getElementById("quickReplies");
  const typingIndicator = document.getElementById("typingIndicator");
  const restartBtn = document.getElementById("restartBtn");
  const langSelect = document.getElementById("langSelect");
  
  // Header & Preferences Elements
  const prefsWrapper = document.getElementById("prefsWrapper");
  const prefsToggleBtn = document.getElementById("prefsToggleBtn");
  const prefsDropdown = document.getElementById("prefsDropdown");
  const closePrefsBtn = document.getElementById("closePrefsBtn");
  const themeToggleBtn = document.getElementById("themeToggleBtn");
  const themeLabel = document.getElementById("themeLabel");
  const voiceToggleBtn = document.getElementById("voiceToggleBtn");
  const voiceLabel = document.getElementById("voiceLabel");
  const sfxToggleBtn = document.getElementById("sfxToggleBtn");
  const sfxLabel = document.getElementById("sfxLabel");
  const audioWave = document.getElementById("audioWave");
  const mascotBadge = document.getElementById("mascotBadge");
  const pupilLeft = document.getElementById("pupilLeft");
  const pupilRight = document.getElementById("pupilRight");
  const matrixCanvas = document.getElementById("matrixCanvas");
  const confettiCanvas = document.getElementById("confettiCanvas");

  const MAX_CHARS = 300;
  let currentLanguage = "en";
  let voiceEnabled = localStorage.getItem("campusiq_voice") === "true";
  let sfxEnabled = localStorage.getItem("campusiq_sfx") !== "false";
  let isCyberpunk = localStorage.getItem("campusiq_theme") === "cyberpunk";

  // Course Database for Admissions Widgets
  const COURSE_DATA = {
    "B.Tech CSE": { fee: 120000, duration: "4 Years", avgPackage: "7.5 LPA", minPct: 60, demand: 95 },
    "B.Tech ECE": { fee: 110000, duration: "4 Years", avgPackage: "6.8 LPA", minPct: 60, demand: 85 },
    "BCA": { fee: 65000, duration: "3 Years", avgPackage: "4.5 LPA", minPct: 50, demand: 88 },
    "MCA": { fee: 85000, duration: "2 Years", avgPackage: "6.2 LPA", minPct: 50, demand: 86 },
    "MBA": { fee: 150000, duration: "2 Years", avgPackage: "8.5 LPA", minPct: 50, demand: 90 },
    "BBA": { fee: 70000, duration: "3 Years", avgPackage: "4.8 LPA", minPct: 50, demand: 80 },
    "B.Com": { fee: 45000, duration: "3 Years", avgPackage: "3.8 LPA", minPct: 45, demand: 75 }
  };

  // ==========================================================
  // 1. PREFERENCES MENU & THEME HANDLING
  // ==========================================================
  function togglePrefsMenu(forceState) {
    if (!prefsDropdown) return;
    const isHidden = prefsDropdown.hasAttribute("hidden");
    const willOpen = forceState !== undefined ? forceState : isHidden;
    if (willOpen) {
      prefsDropdown.removeAttribute("hidden");
      if (prefsToggleBtn) prefsToggleBtn.setAttribute("aria-expanded", "true");
    } else {
      prefsDropdown.setAttribute("hidden", "");
      if (prefsToggleBtn) prefsToggleBtn.setAttribute("aria-expanded", "false");
    }
  }

  window.closePrefsMenu = function() {
    togglePrefsMenu(false);
  };

  if (prefsToggleBtn) {
    prefsToggleBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      togglePrefsMenu();
    });
  }

  if (closePrefsBtn) {
    closePrefsBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      togglePrefsMenu(false);
    });
  }

  document.addEventListener("click", (e) => {
    if (prefsWrapper && !prefsWrapper.contains(e.target)) {
      togglePrefsMenu(false);
    }
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      togglePrefsMenu(false);
    }
  });

  function applyTheme(cyber) {
    isCyberpunk = cyber;
    if (cyber) {
      document.body.classList.add("theme-cyberpunk");
      if (themeLabel) themeLabel.textContent = "Academic";
    } else {
      document.body.classList.remove("theme-cyberpunk");
      if (themeLabel) themeLabel.textContent = "Cyberpunk";
    }
    localStorage.setItem("campusiq_theme", cyber ? "cyberpunk" : "modern");
  }
  applyTheme(isCyberpunk);

  if (themeToggleBtn) {
    themeToggleBtn.addEventListener("click", () => {
      applyTheme(!isCyberpunk);
      playSfx("toggle");
    });
  }

  // Voice Toggle (TTS Accessibility)
  function updateVoiceUI() {
    if (voiceLabel) voiceLabel.textContent = voiceEnabled ? "Voice: ON" : "Voice: OFF";
    if (voiceToggleBtn) voiceToggleBtn.classList.toggle("active", voiceEnabled);
    localStorage.setItem("campusiq_voice", voiceEnabled);
  }
  updateVoiceUI();

  if (voiceToggleBtn) {
    voiceToggleBtn.addEventListener("click", () => {
      voiceEnabled = !voiceEnabled;
      updateVoiceUI();
      playSfx("toggle");
      if (!voiceEnabled && window.speechSynthesis) {
        window.speechSynthesis.cancel();
        setAudioWave(false);
      }
    });
  }

  // SFX Toggle
  function updateSfxUI() {
    if (sfxLabel) sfxLabel.textContent = sfxEnabled ? "SFX: ON" : "SFX: OFF";
    localStorage.setItem("campusiq_sfx", sfxEnabled);
  }
  updateSfxUI();

  if (sfxToggleBtn) {
    sfxToggleBtn.addEventListener("click", () => {
      sfxEnabled = !sfxEnabled;
      updateSfxUI();
      if (sfxEnabled) playSfx("toggle");
    });
  }

  // Language selection (FR-29)
  if (langSelect) {
    langSelect.addEventListener("change", (e) => {
      currentLanguage = e.target.value;
    });
  }

  // ==========================================================
  // 2. WEB AUDIO API SOUND EFFECTS
  // ==========================================================
  let audioCtx = null;
  function getAudioContext() {
    if (!audioCtx) {
      const AudioContext = window.AudioContext || window.webkitAudioContext;
      if (AudioContext) audioCtx = new AudioContext();
    }
    if (audioCtx && audioCtx.state === "suspended") {
      audioCtx.resume();
    }
    return audioCtx;
  }

  function playSfx(type) {
    if (!sfxEnabled) return;
    try {
      const ctx = getAudioContext();
      if (!ctx) return;

      const now = ctx.currentTime;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.connect(gain);
      gain.connect(ctx.destination);

      if (type === "send") {
        osc.type = "sine";
        osc.frequency.setValueAtTime(600, now);
        osc.frequency.exponentialRampToValueAtTime(1200, now + 0.1);
        gain.gain.setValueAtTime(0.08, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.1);
        osc.start(now);
        osc.stop(now + 0.1);
      } else if (type === "receive") {
        osc.type = "sine";
        osc.frequency.setValueAtTime(523.25, now);
        osc.frequency.setValueAtTime(659.25, now + 0.08);
        gain.gain.setValueAtTime(0.1, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.25);
        osc.start(now);
        osc.stop(now + 0.25);
      } else if (type === "celebrate") {
        const notes = [523.25, 659.25, 783.99, 1046.50];
        notes.forEach((freq, i) => {
          const o = ctx.createOscillator();
          const g = ctx.createGain();
          o.connect(g);
          g.connect(ctx.destination);
          o.type = "sine";
          o.frequency.setValueAtTime(freq, now + i * 0.07);
          g.gain.setValueAtTime(0.08, now + i * 0.07);
          g.gain.exponentialRampToValueAtTime(0.001, now + (i + 1) * 0.14);
          o.start(now + i * 0.07);
          o.stop(now + (i + 1) * 0.14);
        });
      } else if (type === "toggle") {
        osc.type = "sine";
        osc.frequency.setValueAtTime(800, now);
        gain.gain.setValueAtTime(0.06, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.04);
        osc.start(now);
        osc.stop(now + 0.04);
      }
    } catch (e) {
      console.warn("Audio SFX notice:", e);
    }
  }

  // ==========================================================
  // 3. TEXT-TO-SPEECH (TTS) & AUDIO WAVEFORM
  // ==========================================================
  function setAudioWave(active) {
    if (audioWave) {
      audioWave.classList.toggle("active", active);
    }
  }

  function speakReply(text) {
    if (!voiceEnabled || !("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();

    const cleanText = text
      .replace(/<[^>]*>/g, "")
      .replace(/[🎓👤🎙️➤👍👎📞✉️🏢🕒•*#]/g, "")
      .replace(/\s+/g, " ")
      .trim();

    if (!cleanText) return;

    const utterance = new SpeechSynthesisUtterance(cleanText);
    utterance.rate = 1.05;
    utterance.pitch = 1.0;

    if (currentLanguage === "hi") {
      utterance.lang = "hi-IN";
    } else {
      utterance.lang = "en-IN";
    }

    utterance.onstart = () => {
      setAudioWave(true);
      setMascotState("speaking");
    };

    utterance.onend = () => {
      setAudioWave(false);
      setMascotState("idle");
    };

    utterance.onerror = () => {
      setAudioWave(false);
      setMascotState("idle");
    };

    window.speechSynthesis.speak(utterance);
  }

  // ==========================================================
  // 4. INTERACTIVE COLLEGE MASCOT / ADVISOR AVATAR
  // ==========================================================
  function setMascotState(state) {
    if (!mascotBadge) return;
    mascotBadge.classList.remove("thinking", "happy");
    if (state === "thinking") {
      mascotBadge.classList.add("thinking");
    } else if (state === "happy") {
      mascotBadge.classList.add("happy");
      setTimeout(() => mascotBadge.classList.remove("happy"), 3000);
    }
  }

  window.addEventListener("mousemove", (e) => {
    if (!pupilLeft || !pupilRight || !mascotBadge) return;
    const rect = mascotBadge.getBoundingClientRect();
    const eyeLeftCenter = { x: rect.left + rect.width * 0.38, y: rect.top + rect.height * 0.48 };
    const eyeRightCenter = { x: rect.left + rect.width * 0.62, y: rect.top + rect.height * 0.48 };

    const maxShift = 3.5;

    const angleL = Math.atan2(e.clientY - eyeLeftCenter.y, e.clientX - eyeLeftCenter.x);
    const angleR = Math.atan2(e.clientY - eyeRightCenter.y, e.clientX - eyeRightCenter.x);

    const shiftLx = Math.cos(angleL) * maxShift;
    const shiftLy = Math.sin(angleL) * maxShift;
    const shiftRx = Math.cos(angleR) * maxShift;
    const shiftRy = Math.sin(angleR) * maxShift;

    pupilLeft.setAttribute("cx", 38 + shiftLx);
    pupilLeft.setAttribute("cy", 48 + shiftLy);
    pupilRight.setAttribute("cx", 62 + shiftRx);
    pupilRight.setAttribute("cy", 48 + shiftRy);
  });

  if (mascotBadge) {
    mascotBadge.addEventListener("click", () => {
      setMascotState("happy");
      playSfx("celebrate");
      launchConfetti();
    });
  }

  // ==========================================================
  // 5. IN-CHAT ADMISSIONS WIDGETS
  // ==========================================================

  // A. Scholarship & Fee Calculator Widget
  function createFeeCalculatorWidget(targetCourse) {
    const defaultCourse = targetCourse && COURSE_DATA[targetCourse] ? targetCourse : "BCA";
    const widgetId = "calc_" + Math.random().toString(36).substr(2, 8);

    const card = document.createElement("div");
    card.className = "chat-widget-card fee-calc-widget";
    card.id = widgetId;

    let optionsHtml = "";
    Object.keys(COURSE_DATA).forEach((c) => {
      optionsHtml += `<option value="${c}" ${c === defaultCourse ? "selected" : ""}>${c} (Base: ₹${COURSE_DATA[c].fee.toLocaleString()}/yr)</option>`;
    });

    card.innerHTML = `
      <div class="widget-header">
        <span class="widget-title">🧮 Tuition & Merit Scholarship Estimator</span>
        <span class="widget-label">Official Estimator</span>
      </div>
      <div class="widget-row">
        <label class="widget-label">Select Degree Program:</label>
        <select class="widget-select select-course">
          ${optionsHtml}
        </select>
      </div>
      <div class="widget-row">
        <div style="display: flex; justify-content: space-between;">
          <label class="widget-label">Your Qualifying Examination Percentage:</label>
          <span class="widget-slider-val slider-percent-display">85%</span>
        </div>
        <div class="widget-slider-wrapper">
          <input type="range" class="widget-range range-percent" min="50" max="100" value="85" step="1">
        </div>
      </div>
      <div class="calc-results-box">
        <div class="result-breakdown">
          <span class="result-fee-original original-fee-val">₹65,000 / yr</span>
          <span class="result-discount-badge discount-tag">25% Merit Scholarship</span>
        </div>
        <div class="result-final-price">
          <div class="final-amount net-fee-val">₹48,750</div>
          <div class="final-amount-label">Estimated Annual Tuition</div>
        </div>
      </div>
      <button class="btn-widget-action btn-apply-calc">
        📋 Inquire About This Scholarship
      </button>
    `;

    const selectCourse = card.querySelector(".select-course");
    const rangePercent = card.querySelector(".range-percent");
    const percentDisplay = card.querySelector(".slider-percent-display");
    const originalFeeVal = card.querySelector(".original-fee-val");
    const discountTag = card.querySelector(".discount-tag");
    const netFeeVal = card.querySelector(".net-fee-val");
    const applyBtn = card.querySelector(".btn-apply-calc");

    function updateCalculations() {
      const course = selectCourse.value;
      const pct = parseInt(rangePercent.value, 10);
      percentDisplay.textContent = `${pct}%`;

      const baseFee = COURSE_DATA[course].fee;
      let discountPct = 0;
      let discountLabel = "Standard Tuition (No Scholarship)";

      if (pct >= 90) {
        discountPct = 50;
        discountLabel = "🎉 50% High-Achiever Merit Scholarship";
      } else if (pct >= 80) {
        discountPct = 25;
        discountLabel = "⭐ 25% Merit Scholarship";
      } else if (pct >= 70) {
        discountPct = 15;
        discountLabel = "✨ 15% Academic Scholarship";
      }

      const savings = Math.round(baseFee * (discountPct / 100));
      const netFee = baseFee - savings;

      originalFeeVal.textContent = `₹${baseFee.toLocaleString()} / yr`;
      discountTag.textContent = discountLabel;
      netFeeVal.textContent = `₹${netFee.toLocaleString()}`;
    }

    selectCourse.addEventListener("change", () => {
      updateCalculations();
      playSfx("toggle");
    });
    rangePercent.addEventListener("input", updateCalculations);

    applyBtn.addEventListener("click", () => {
      const course = selectCourse.value;
      const pct = rangePercent.value;
      chatInput.value = `I scored ${pct}% in 12th. How can I apply for the ${course} scholarship?`;
      sendMessage();
    });

    updateCalculations();
    return card;
  }

  // B. Degree Program Comparison Widget
  function createCourseCompareWidget(c1 = "B.Tech CSE", c2 = "BCA") {
    const card = document.createElement("div");
    card.className = "chat-widget-card course-compare-widget";

    const d1 = COURSE_DATA[c1] || COURSE_DATA["B.Tech CSE"];
    const d2 = COURSE_DATA[c2] || COURSE_DATA["BCA"];

    card.innerHTML = `
      <div class="widget-header">
        <span class="widget-title">⚖️ Degree Program Comparison</span>
        <span class="widget-label">Side-by-Side</span>
      </div>
      <div class="battle-comparison-grid">
        <div class="battle-col">
          <div class="battle-course-name">${c1}</div>
          <div class="battle-metric"><span>Duration:</span> <strong>${d1.duration}</strong></div>
          <div class="battle-metric"><span>Annual Fee:</span> <strong>₹${d1.fee.toLocaleString()}</strong></div>
          <div class="battle-metric"><span>Avg Placement:</span> <strong>${d1.avgPackage}</strong></div>
          <div>
            <div class="battle-metric"><span>Industry Demand:</span> <strong>${d1.demand}%</strong></div>
            <div class="metric-bar-bg"><div class="metric-bar-fill" style="width: ${d1.demand}%"></div></div>
          </div>
        </div>
        <div class="battle-col">
          <div class="battle-course-name">${c2}</div>
          <div class="battle-metric"><span>Duration:</span> <strong>${d2.duration}</strong></div>
          <div class="battle-metric"><span>Annual Fee:</span> <strong>₹${d2.fee.toLocaleString()}</strong></div>
          <div class="battle-metric"><span>Avg Placement:</span> <strong>${d2.avgPackage}</strong></div>
          <div>
            <div class="battle-metric"><span>Industry Demand:</span> <strong>${d2.demand}%</strong></div>
            <div class="metric-bar-bg"><div class="metric-bar-fill" style="width: ${d2.demand}%"></div></div>
          </div>
        </div>
      </div>
      <div style="display: flex; gap: 8px;">
        <button class="btn-widget-action" style="flex:1" onclick="selectCourseToEnquire('${c1}')">Enquire ${c1}</button>
        <button class="btn-widget-action" style="flex:1" onclick="selectCourseToEnquire('${c2}')">Enquire ${c2}</button>
      </div>
    `;
    return card;
  }

  window.selectCourseToEnquire = function(course) {
    chatInput.value = `Tell me about the ${course} syllabus and admission eligibility`;
    sendMessage();
  };

  // ==========================================================
  // 6. SPECIAL FX: CANVAS CONFETTI & MATRIX RAIN (ON-DEMAND)
  // ==========================================================
  function launchConfetti() {
    if (!confettiCanvas) return;
    const ctx = confettiCanvas.getContext("2d");
    confettiCanvas.width = window.innerWidth;
    confettiCanvas.height = window.innerHeight;

    const particles = [];
    const colors = ["#1d4ed8", "#38bdf8", "#059669", "#d97706", "#7c3aed"];

    for (let i = 0; i < 90; i++) {
      particles.push({
        x: confettiCanvas.width / 2,
        y: confettiCanvas.height * 0.4,
        vx: (Math.random() - 0.5) * 14,
        vy: (Math.random() - 0.7) * 15,
        size: Math.random() * 8 + 4,
        color: colors[Math.floor(Math.random() * colors.length)],
        rotation: Math.random() * 360,
        vr: (Math.random() - 0.5) * 10,
        opacity: 1
      });
    }

    let frame = 0;
    function animate() {
      ctx.clearRect(0, 0, confettiCanvas.width, confettiCanvas.height);
      particles.forEach((p) => {
        p.x += p.vx;
        p.y += p.vy;
        p.vy += 0.35;
        p.vx *= 0.98;
        p.rotation += p.vr;
        p.opacity -= 0.012;

        ctx.save();
        ctx.translate(p.x, p.y);
        ctx.rotate((p.rotation * Math.PI) / 180);
        ctx.fillStyle = p.color;
        ctx.globalAlpha = Math.max(0, p.opacity);
        ctx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size);
        ctx.restore();
      });

      frame++;
      if (frame < 90) {
        requestAnimationFrame(animate);
      } else {
        ctx.clearRect(0, 0, confettiCanvas.width, confettiCanvas.height);
      }
    }
    requestAnimationFrame(animate);
  }

  // Matrix Rain FX
  let matrixInterval = null;
  function toggleMatrix(forceState) {
    if (!matrixCanvas) return;
    const shouldActive = forceState !== undefined ? forceState : !matrixCanvas.classList.contains("active");

    if (shouldActive) {
      matrixCanvas.classList.add("active");
      const ctx = matrixCanvas.getContext("2d");
      matrixCanvas.width = window.innerWidth;
      matrixCanvas.height = window.innerHeight;

      const characters = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZアカサタナハマヤラワガザダバパイキシチニヒミリヰギジヂビピ";
      const fontSize = 16;
      const columns = Math.floor(matrixCanvas.width / fontSize);
      const drops = Array(columns).fill(1);

      if (matrixInterval) clearInterval(matrixInterval);
      matrixInterval = setInterval(() => {
        ctx.fillStyle = "rgba(0, 0, 0, 0.05)";
        ctx.fillRect(0, 0, matrixCanvas.width, matrixCanvas.height);

        ctx.fillStyle = "#00ff66";
        ctx.font = `${fontSize}px monospace`;

        for (let i = 0; i < drops.length; i++) {
          const text = characters.charAt(Math.floor(Math.random() * characters.length));
          ctx.fillText(text, i * fontSize, drops[i] * fontSize);

          if (drops[i] * fontSize > matrixCanvas.height && Math.random() > 0.975) {
            drops[i] = 0;
          }
          drops[i]++;
        }
      }, 33);
    } else {
      matrixCanvas.classList.remove("active");
      if (matrixInterval) clearInterval(matrixInterval);
    }
  }

  if (matrixCanvas) {
    matrixCanvas.addEventListener("click", () => toggleMatrix(false));
  }

  window.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && matrixCanvas && matrixCanvas.classList.contains("active")) {
      toggleMatrix(false);
    }
  });

  window.triggerEasterEgg = function(type) {
    if (type === "matrix") {
      toggleMatrix();
    } else if (type === "party") {
      launchConfetti();
      playSfx("celebrate");
      setMascotState("happy");
    } else if (type === "calc") {
      appendWidgetMessage(createFeeCalculatorWidget("BCA"));
    } else if (type === "compare") {
      appendWidgetMessage(createCourseCompareWidget("B.Tech CSE", "BCA"));
    }
  };

  function appendWidgetMessage(widgetElement) {
    const row = document.createElement("div");
    row.className = "message-row bot-row";
    row.innerHTML = `
      <div class="avatar bot-avatar">🎓</div>
      <div class="bubble-container" style="width: 100%;">
        <div class="bubble-meta"><span>${getFormattedTime()}</span> <span class="intent-badge">Admissions Tool</span></div>
      </div>
    `;
    row.querySelector(".bubble-container").prepend(widgetElement);
    chatMessages.appendChild(row);
    scrollToBottom();
    playSfx("receive");
  }

  // ==========================================================
  // 7. CHAT LOGIC & INTEGRATION
  // ==========================================================
  chatInput.addEventListener("input", () => {
    const len = chatInput.value.length;
    charCounter.textContent = `${len}/${MAX_CHARS}`;
    if (len > MAX_CHARS) {
      chatInput.value = chatInput.value.substring(0, MAX_CHARS);
      charCounter.textContent = `${MAX_CHARS}/${MAX_CHARS}`;
    }
  });

  chatInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  sendBtn.addEventListener("click", () => sendMessage());

  restartBtn.addEventListener("click", async () => {
    if (confirm("Restart enquiry conversation and clear dialogue memory?")) {
      try {
        await fetch("/api/restart", { method: "POST" });
      } catch (err) {
        console.error("Error restarting session:", err);
      }
      chatMessages.innerHTML = "";
      renderWelcomeMessage();
      playSfx("toggle");
    }
  });

  // Voice Input (STT)
  let recognition = null;
  if ("webkitSpeechRecognition" in window || "SpeechRecognition" in window) {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;

    recognition.onstart = () => {
      micBtn.classList.add("listening");
      micBtn.title = "Listening... Speak your admission question now";
      setAudioWave(true);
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
      setAudioWave(false);
    };

    recognition.onend = () => {
      micBtn.classList.remove("listening");
      micBtn.title = "Voice Input (Speak your question)";
      setAudioWave(false);
    };

    micBtn.addEventListener("click", () => {
      if (micBtn.classList.contains("listening")) {
        recognition.stop();
      } else {
        if (currentLanguage === "hi") recognition.lang = "hi-IN";
        else recognition.lang = "en-IN";
        recognition.start();
      }
    });
  } else {
    micBtn.style.display = "none";
  }

  function getFormattedTime() {
    return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  }

  function appendUserMessage(text) {
    const row = document.createElement("div");
    row.className = "message-row user-row";
    row.innerHTML = `
      <div class="avatar user-avatar">👤</div>
      <div class="bubble-container">
        <div class="message-bubble">${escapeHtml(text)}</div>
        <div class="bubble-meta"><span>${getFormattedTime()}</span></div>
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
              <button class="btn-feedback" title="Helpful answer" onclick="submitFeedback(${chatLogId}, 1, this)">👍</button>
              <button class="btn-feedback" title="Needs improvement" onclick="submitFeedback(${chatLogId}, -1, this)">👎</button>
            </div>
          ` : ""}
        </div>
      </div>
    `;

    // Append widgets if applicable
    if (data.widget === "fee_calculator") {
      const widget = createFeeCalculatorWidget(data.course);
      row.querySelector(".bubble-container").appendChild(widget);
    } else if (data.widget === "course_compare") {
      const widget = createCourseCompareWidget(data.course || "B.Tech CSE", "BCA");
      row.querySelector(".bubble-container").appendChild(widget);
    }

    chatMessages.appendChild(row);
    scrollToBottom();

    // Trigger voice output
    speakReply(data.reply);

    // Update quick replies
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
        if (chipText.includes("Fee Calculator") || chipText.includes("Calculator")) {
          appendWidgetMessage(createFeeCalculatorWidget());
        } else if (chipText.includes("Compare") || chipText.includes("Comparison")) {
          appendWidgetMessage(createCourseCompareWidget("B.Tech CSE", "BCA"));
        } else {
          chatInput.value = chipText;
          sendMessage();
        }
      });
      quickRepliesContainer.appendChild(btn);
    });
  }

  async function sendMessage() {
    const raw = chatInput.value.trim();
    if (!raw) return;

    // Command Check
    const lower = raw.toLowerCase();
    if (lower === "/matrix") {
      chatInput.value = "";
      toggleMatrix();
      return;
    } else if (lower === "/party") {
      chatInput.value = "";
      window.triggerEasterEgg("party");
      return;
    } else if (lower === "/cyberpunk") {
      chatInput.value = "";
      applyTheme(!isCyberpunk);
      return;
    } else if (lower === "/calc") {
      chatInput.value = "";
      appendWidgetMessage(createFeeCalculatorWidget());
      return;
    } else if (lower === "/compare") {
      chatInput.value = "";
      appendWidgetMessage(createCourseCompareWidget());
      return;
    } else if (lower === "/help") {
      chatInput.value = "";
      appendBotMessage({
        reply: "CampusIQ Admissions Help & Shortcuts:\n• /calc — Scholarship and fee estimator\n• /compare — Degree program comparison\n• /cyberpunk — Toggle visual theme\n• /party — Celebration confetti effect\n• /matrix — Matrix digital rain animation",
        intent: "help"
      });
      return;
    }

    appendUserMessage(raw);
    chatInput.value = "";
    charCounter.textContent = `0/${MAX_CHARS}`;
    sendBtn.disabled = true;

    playSfx("send");
    showTypingIndicator();
    setMascotState("thinking");

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: raw, language: currentLanguage })
      });

      const data = await response.json();
      hideTypingIndicator();
      setMascotState("idle");
      playSfx("receive");
      appendBotMessage(data);
    } catch (err) {
      hideTypingIndicator();
      setMascotState("idle");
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
    safe = safe.replace(/\n/g, "<br>");
    safe = safe.replace(/(📞|✉️|🏢|🕒|•)/g, "<strong>$1</strong>");
    return safe;
  }

  function renderWelcomeMessage() {
    appendBotMessage({
      reply: "Hello! Welcome to the CampusIQ Admissions & Student Enquiry Service. 👋\n\nI can assist you with official information on:\n• Degree programs and specializations\n• Eligibility criteria and entrance cutoffs\n• Tuition fee structures and scholarships\n• Application deadlines and hostel facilities\n\nHow can I help you today?",
      intent: "welcome",
      quick_replies: [
        "Programs Offered",
        "Tuition & Fees",
        "Eligibility Criteria",
        "Scholarships",
        "Application Deadlines",
        "Hostel Facilities",
        "🧮 Fee Calculator",
        "⚖️ Compare Degrees"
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
          playSfx("celebrate");
          setMascotState("happy");
          launchConfetti();
        } else {
          btn.classList.add("active-down");
          playSfx("toggle");
        }
      }
    } catch (err) {
      console.error("Feedback submission error:", err);
    }
  };

  // Initial welcome message
  renderWelcomeMessage();
});
