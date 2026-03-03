// Robust client logic with session management, loader, toast, and code viewer.

(function () {
  // State
  let sessionId = localStorage.getItem("ag_session_id");
  let lastScriptContent = null;
  let lastFilename = "script.txt";

  // Helper: DOM
  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  // Elements
  let generateBtn, downloadBtn, newSessionBtn, loadingOverlay, resultSection, errorSection, summaryEl, errorEl, toastEl, codeContentEl, filenameDisplayEl;

  document.addEventListener("DOMContentLoaded", () => {
    generateBtn = $("#generateBtn");
    downloadBtn = $("#downloadBtn");
    newSessionBtn = $("#newSessionBtn"); // New button
    loadingOverlay = $("#loadingOverlay");
    resultSection = $("#resultSection");
    errorSection = $("#errorSection");
    summaryEl = $("#summary");
    errorEl = $("#errorMessage");
    toastEl = $("#toast");
    codeContentEl = $("#codeContent");
    filenameDisplayEl = $("#filenameDisplay");

    if (!generateBtn) {
      console.error("Generate button not found. Check IDs in HTML.");
      return;
    }

    // Initialize Session
    ensureSession();

    // Bind events
    generateBtn.addEventListener("click", onGenerateClick);
    downloadBtn?.addEventListener("click", onDownloadClick);
    newSessionBtn?.addEventListener("click", createNewSession);
  });

  async function ensureSession() {
    if (!sessionId) {
      await createNewSession();
    } else {
      console.log("Restored Session ID:", sessionId);
    }
  }

  async function createNewSession() {
    try {
      const res = await fetch("/session", { method: "POST" });
      if (!res.ok) throw new Error("Failed to create session");
      const data = await res.json();
      sessionId = data.session_id;
      localStorage.setItem("ag_session_id", sessionId);
      showToast("New session started", "success");
      console.log("New Session ID:", sessionId);
      
      // Optional: Clear UI on new session
      resetUI();
    } catch (e) {
      console.error(e);
      showToast("Could not create session", "error");
    }
  }

  function resetUI() {
    resultSection.classList.add("hidden");
    errorSection.classList.add("hidden");
    summaryEl.textContent = "";
    codeContentEl.textContent = "";
    lastScriptContent = null;
  }

  function toggleLoading(visible) {
    if (visible) {
      loadingOverlay.classList.remove("hidden");
      loadingOverlay.setAttribute("aria-hidden", "false");
      generateBtn.disabled = true;
      downloadBtn.disabled = true;
    } else {
      loadingOverlay.classList.add("hidden");
      loadingOverlay.setAttribute("aria-hidden", "true");
      generateBtn.disabled = false;
      downloadBtn.disabled = false;
    }
  }

  function showToast(message, type = "success", duration = 3000) {
    toastEl.textContent = message;
    toastEl.className = `toast ${type}`;
    toastEl.classList.remove("hidden");
    // Clear previous timeout if any (simple implementation)
    if (showToast._timer) clearTimeout(showToast._timer);
    showToast._timer = setTimeout(() => {
      toastEl.classList.add("hidden");
    }, duration);
  }

  function showSuccess(data) {
    summaryEl.textContent = data.summary || "No summary provided.";
    codeContentEl.textContent = data.script_code || "";
    lastScriptContent = data.script_code;
    lastFilename = data.filename || "script.txt";
    filenameDisplayEl.textContent = lastFilename;

    resultSection.classList.remove("hidden");
    showToast("Script generated successfully!", "success");
  }

  function showError(message) {
    errorEl.textContent = message;
    errorSection.classList.remove("hidden");
    showToast(message, "error", 5000);
  }

  async function onGenerateClick() {
    const nlPromptEl = $("#nlPrompt");
    const toolEl = $$("input[name='tool']").find((i) => i.checked);

    const nlPrompt = nlPromptEl?.value || "";
    const tool = toolEl?.value || null;

    if (!nlPrompt.trim()) {
      showError("Please enter a prompt.");
      return;
    }
    if (!tool) {
      showError("Please select a tool.");
      return;
    }

    resetUI();
    toggleLoading(true);

    // Timeout logic
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 600000); // 10 mins

    try {
      const response = await fetch("/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          nl_prompt: nlPrompt,
          target_tool: tool,
          session_id: sessionId 
        }),
        signal: controller.signal
      });

      clearTimeout(timeoutId);

      if (!response.ok) {
        let message = `Request failed (${response.status})`;
        try {
          const errData = await response.json();
          message = errData.error || message;
        } catch {
          message = await response.text();
        }
        throw new Error(message);
      }

      const data = await response.json();
      showSuccess(data);

    } catch (err) {
      if (err.name === "AbortError") {
        showError("Request timed out. Please try again.");
      } else {
        showError(err.message || "Unknown error occurred");
      }
    } finally {
      toggleLoading(false);
    }
  }

  function onDownloadClick() {
    if (!lastScriptContent) return;
    const blob = new Blob([lastScriptContent], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = lastFilename;
    document.body.appendChild(a);
    a.click();
    setTimeout(() => {
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    }, 0);
  }
})();