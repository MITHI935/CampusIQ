let intentChart = null;
let volumeChart = null;
let currentIntentsList = [];

document.addEventListener("DOMContentLoaded", () => {
  initNavigation();
  loadAnalytics();
  loadKnowledgeBase();
  loadUnanswered();

  // Retrain button handler (FR-23)
  const retrainBtn = document.getElementById("retrainBtn");
  if (retrainBtn) {
    retrainBtn.addEventListener("click", triggerRetrain);
  }
});

function initNavigation() {
  const navLinks = document.querySelectorAll(".nav-link[data-target]");
  navLinks.forEach(link => {
    link.addEventListener("click", (e) => {
      e.preventDefault();
      navLinks.forEach(l => l.classList.remove("active"));
      link.classList.add("active");

      const targetId = link.getAttribute("data-target");
      document.querySelectorAll(".admin-section").forEach(sec => sec.style.display = "none");
      const activeSection = document.getElementById(targetId);
      if (activeSection) activeSection.style.display = "flex";
    });
  });
}

// ==========================================
// 1. ANALYTICS (FR-26, FR-27)
// ==========================================
async function loadAnalytics() {
  try {
    const res = await fetch("/admin/analytics");
    if (!res.ok) return;
    const data = await res.json();

    document.getElementById("totalChatsVal").textContent = data.total_chats;
    document.getElementById("fallbackRateVal").textContent = `${data.fallback_rate}%`;
    document.getElementById("satisfactionVal").textContent = `${data.satisfaction_rate}%`;
    document.getElementById("feedbackCounts").textContent = `(${data.thumbs_up} 👍 / ${data.thumbs_down} 👎)`;

    // Top 10 queries table
    const topQTable = document.getElementById("topQuestionsBody");
    topQTable.innerHTML = "";
    if (data.top_questions && data.top_questions.length > 0) {
      data.top_questions.forEach((q, idx) => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td>${idx + 1}</td>
          <td><strong>${escapeHtml(q.user_message)}</strong></td>
          <td><span class="badge badge-blue">${q.frequency} asks</span></td>
        `;
        topQTable.appendChild(tr);
      });
    } else {
      topQTable.innerHTML = `<tr><td colspan="3" style="text-align:center; color:#94a3b8;">No chat records yet.</td></tr>`;
    }

    // Render Charts
    renderIntentChart(data.intent_dist);
    renderVolumeChart(data.daily_volume);
  } catch (err) {
    console.error("Error loading analytics:", err);
  }
}

function renderIntentChart(intentDist) {
  const ctx = document.getElementById("intentChartCanvas").getContext("2d");
  if (intentChart) intentChart.destroy();

  const labels = intentDist.map(i => i.intent || "Unknown");
  const counts = intentDist.map(i => i.count);

  intentChart = new Chart(ctx, {
    type: "doughnut",
    data: {
      labels: labels,
      datasets: [{
        data: counts,
        backgroundColor: [
          "#2563eb", "#3b82f6", "#60a5fa", "#10b981", "#34d399",
          "#f59e0b", "#fbbf24", "#ef4444", "#8b5cf6", "#ec4899",
          "#06b6d4", "#14b8a6", "#64748b", "#a855f7"
        ]
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: "right", labels: { boxWidth: 12, font: { size: 11 } } }
      }
    }
  });
}

function renderVolumeChart(dailyVolume) {
  const ctx = document.getElementById("volumeChartCanvas").getContext("2d");
  if (volumeChart) volumeChart.destroy();

  const labels = dailyVolume.map(d => d.day);
  const counts = dailyVolume.map(d => d.count);

  volumeChart = new Chart(ctx, {
    type: "line",
    data: {
      labels: labels.length ? labels : ["Today"],
      datasets: [{
        label: "Queries / Day",
        data: counts.length ? counts : [0],
        borderColor: "#2563eb",
        backgroundColor: "rgba(37, 99, 235, 0.1)",
        tension: 0.3,
        fill: true,
        pointBackgroundColor: "#2563eb"
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: { beginAtZero: true, ticks: { precision: 0 } }
      }
    }
  });
}

// ==========================================
// 2. KNOWLEDGE BASE CRUD (FR-20)
// ==========================================
async function loadKnowledgeBase() {
  try {
    const res = await fetch("/admin/intents");
    if (!res.ok) return;
    const intents = await res.json();
    currentIntentsList = intents;

    const tbody = document.getElementById("kbTableBody");
    tbody.innerHTML = "";

    // Populate dropdown for 1-click fallback conversion as well
    const fallbackIntentSelect = document.getElementById("fallbackIntentSelect");
    if (fallbackIntentSelect) {
      fallbackIntentSelect.innerHTML = `<option value="">Select target intent...</option>`;
      intents.forEach(i => {
        fallbackIntentSelect.innerHTML += `<option value="${i.id}">${i.name}</option>`;
      });
    }

    intents.forEach(intent => {
      const primaryAns = intent.answers && intent.answers.length > 0 
        ? intent.answers[0].answer_text 
        : "(No answer configured)";

      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td><strong>${intent.name}</strong></td>
        <td>${escapeHtml(intent.description || "-")}</td>
        <td><span class="badge badge-blue">${intent.phrase_count} phrases</span></td>
        <td style="max-width: 280px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">
          ${escapeHtml(primaryAns)}
        </td>
        <td>
          <button class="btn-sm" onclick="openPhraseModal(${intent.id}, '${intent.name}')">+ Phrase</button>
          <button class="btn-sm" onclick="openAnswerModal(${intent.id}, '${intent.name}')">Edit Answer</button>
        </td>
      `;
      tbody.appendChild(tr);
    });
  } catch (err) {
    console.error("Error loading knowledge base:", err);
  }
}

// Search KB table
document.getElementById("kbSearchInput")?.addEventListener("input", (e) => {
  const query = e.target.value.toLowerCase();
  const rows = document.querySelectorAll("#kbTableBody tr");
  rows.forEach(row => {
    const text = row.textContent.toLowerCase();
    row.style.display = text.includes(query) ? "" : "none";
  });
});

// Add Phrase Modal
window.openPhraseModal = function(intentId, intentName) {
  document.getElementById("phraseIntentId").value = intentId;
  document.getElementById("phraseIntentName").textContent = intentName;
  document.getElementById("newPhraseInput").value = "";
  document.getElementById("phraseModal").style.display = "flex";
};

document.getElementById("savePhraseBtn")?.addEventListener("click", async () => {
  const intentId = document.getElementById("phraseIntentId").value;
  const phrase = document.getElementById("newPhraseInput").value.trim();
  if (!phrase) return alert("Please enter a training phrase");

  const res = await fetch("/admin/intents", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      action: "add_phrase",
      intent_id: intentId,
      phrase: phrase
    })
  });
  if (res.ok) {
    closeModal("phraseModal");
    alert("Phrase added! Retrain model to activate.");
    loadKnowledgeBase();
  }
});

// Edit Answer Modal (Under 1 minute live answer update)
window.openAnswerModal = function(intentId, intentName) {
  const intent = currentIntentsList.find(i => i.id === intentId);
  if (!intent) return;

  document.getElementById("answerIntentId").value = intentId;
  document.getElementById("answerIntentName").textContent = intentName;

  const firstAns = intent.answers && intent.answers.length > 0 ? intent.answers[0] : null;
  document.getElementById("answerId").value = firstAns ? firstAns.id : "";
  document.getElementById("answerTextInput").value = firstAns ? firstAns.answer_text : "";
  document.getElementById("answerModal").style.display = "flex";
};

document.getElementById("saveAnswerBtn")?.addEventListener("click", async () => {
  const intentId = document.getElementById("answerIntentId").value;
  const answerId = document.getElementById("answerId").value;
  const answerText = document.getElementById("answerTextInput").value.trim();
  if (!answerText) return alert("Answer text cannot be empty");

  let res;
  if (answerId) {
    res = await fetch("/admin/intents", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        target: "answer",
        id: answerId,
        answer_text: answerText
      })
    });
  } else {
    res = await fetch("/admin/intents", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        action: "add_answer",
        intent_id: intentId,
        answer_text: answerText
      })
    });
  }

  if (res.ok) {
    closeModal("answerModal");
    alert("Answer updated live! Changes are active immediately.");
    loadKnowledgeBase();
  }
});

// Add New Intent Modal
document.getElementById("addIntentBtn")?.addEventListener("click", () => {
  document.getElementById("newIntentModal").style.display = "flex";
});

document.getElementById("saveNewIntentBtn")?.addEventListener("click", async () => {
  const name = document.getElementById("newIntentName").value.trim();
  const desc = document.getElementById("newIntentDesc").value.trim();
  const phrase = document.getElementById("newIntentPhrase").value.trim();
  const answer = document.getElementById("newIntentAnswer").value.trim();

  if (!name) return alert("Intent name is required");

  const res = await fetch("/admin/intents", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      action: "create_intent",
      name: name,
      description: desc,
      starter_phrase: phrase,
      starter_answer: answer
    })
  });

  const data = await res.json();
  if (res.ok) {
    closeModal("newIntentModal");
    alert(`Intent '${name}' created! Remember to click Retrain.`);
    loadKnowledgeBase();
  } else {
    alert(data.error || "Failed to create intent");
  }
});

// ==========================================
// 3. UNANSWERED (FALLBACK) QUERIES (FR-21, FR-22)
// ==========================================
async function loadUnanswered() {
  try {
    const res = await fetch("/admin/unanswered");
    if (!res.ok) return;
    const unanswered = await res.json();

    const tbody = document.getElementById("unansweredTableBody");
    tbody.innerHTML = "";

    const pending = unanswered.filter(u => u.status === "pending");
    document.getElementById("unansweredBadge").textContent = pending.length;

    if (unanswered.length === 0) {
      tbody.innerHTML = `<tr><td colspan="5" style="text-align:center; color:#94a3b8;">No fallback queries logged!</td></tr>`;
      return;
    }

    unanswered.forEach(item => {
      const tr = document.createElement("tr");
      const statusBadge = item.status === "pending"
        ? `<span class="badge badge-yellow">Pending</span>`
        : (item.status === "added_to_intent" ? `<span class="badge badge-green">Added</span>` : `<span class="badge badge-red">Ignored</span>`);

      tr.innerHTML = `
        <td><strong>${escapeHtml(item.message)}</strong></td>
        <td><span class="badge badge-blue">${item.count}</span></td>
        <td>${statusBadge}</td>
        <td>${item.created_at}</td>
        <td>
          ${item.status === "pending" ? `
            <button class="btn-sm" onclick="openConvertModal(${item.id}, '${escapeQuotes(item.message)}')">⚡ 1-Click Add</button>
            <button class="btn-sm" onclick="ignoreQuery(${item.id})">Ignore</button>
          ` : "-"}
        </td>
      `;
      tbody.appendChild(tr);
    });
  } catch (err) {
    console.error("Error loading unanswered queries:", err);
  }
}

window.openConvertModal = function(id, msg) {
  document.getElementById("convertQueryId").value = id;
  document.getElementById("convertQueryText").textContent = msg;
  document.getElementById("convertModal").style.display = "flex";
};

document.getElementById("executeConvertBtn")?.addEventListener("click", async () => {
  const queryId = document.getElementById("convertQueryId").value;
  const intentId = document.getElementById("fallbackIntentSelect").value;
  if (!intentId) return alert("Please select an intent");

  const res = await fetch("/admin/unanswered", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      action: "convert",
      id: queryId,
      intent_id: intentId
    })
  });

  if (res.ok) {
    closeModal("convertModal");
    alert("Query successfully converted into training phrase! Retrain model to activate.");
    loadUnanswered();
    loadKnowledgeBase();
  }
});

window.ignoreQuery = async function(id) {
  if (confirm("Mark this query as ignored?")) {
    await fetch("/admin/unanswered", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action: "ignore", id: id })
    });
    loadUnanswered();
  }
};

// ==========================================
// 4. RETRAIN MODEL (FR-23)
// ==========================================
async function triggerRetrain() {
  const btn = document.getElementById("retrainBtn");
  const originalText = btn.innerHTML;
  btn.disabled = true;
  btn.innerHTML = "⏳ Retraining...";

  try {
    const res = await fetch("/admin/retrain", { method: "POST" });
    const data = await res.json();
    if (res.ok) {
      alert(`🎉 Model Retrained Successfully!\n• Samples: ${data.stats.samples}\n• Intents: ${data.stats.intents_count}\n• Training Accuracy: ${data.stats.training_accuracy}%`);
      loadAnalytics();
    } else {
      alert("Retraining error: " + (data.message || "Failed"));
    }
  } catch (err) {
    alert("Network error while retraining: " + err);
  } finally {
    btn.disabled = false;
    btn.innerHTML = originalText;
  }
}

// Modal helper
window.closeModal = function(id) {
  document.getElementById(id).style.display = "none";
};

function escapeHtml(text) {
  if (!text) return "";
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

function escapeQuotes(text) {
  return text.replace(/'/g, "\\'").replace(/"/g, '&quot;');
}
