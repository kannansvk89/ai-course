/**
 * Coordinates VisionAI API calls, health indicator, session prediction history
 * in localStorage, confirmation modals, and toast notifications.
 */
(() => {
  const HISTORY_STORAGE_KEY = "visionai_cifar10_history_v1";
  const MAX_HISTORY_ITEMS = 24;

  let isPredicting = false;

  const elements = {
    predictBtn: null,
    predictSpinner: null,
    predictBtnText: null,
    clearCurrentBtn: null,
    clearHistoryBtn: null,
    historyEmptyState: null,
    historyGrid: null,
    historyCountBadge: null,
    confirmModal: null,
    modalCancelBtn: null,
    modalConfirmBtn: null,
    statusBadge: null,
    statusText: null,
  };

  window.AppToast = {
    show(message, type = "info") {
      const container = document.getElementById("toast-container");
      if (!container) return;

      const toast = document.createElement("div");
      toast.className = `toast toast-${type}`;
      toast.textContent = message;
      container.appendChild(toast);

      setTimeout(() => {
        toast.style.opacity = "0";
        toast.style.transform = "translateY(6px)";
        toast.style.transition = "opacity 0.2s ease, transform 0.2s ease";
        setTimeout(() => toast.remove(), 220);
      }, 3600);
    },
  };

  function cacheElements() {
    elements.predictBtn = document.getElementById("predict-btn");
    elements.predictSpinner = document.getElementById("predict-spinner");
    elements.predictBtnText = document.getElementById("predict-btn-text");
    elements.clearCurrentBtn = document.getElementById("clear-current-btn");
    elements.clearHistoryBtn = document.getElementById("clear-history-btn");
    elements.historyEmptyState = document.getElementById("history-empty-state");
    elements.historyGrid = document.getElementById("history-grid");
    elements.historyCountBadge = document.getElementById("history-count-badge");
    elements.confirmModal = document.getElementById("confirm-modal");
    elements.modalCancelBtn = document.getElementById("modal-cancel-btn");
    elements.modalConfirmBtn = document.getElementById("modal-confirm-btn");
    elements.statusBadge = document.getElementById("model-status-badge");
    elements.statusText = document.getElementById("model-status-text");
  }

  function loadHistory() {
    try {
      const raw = localStorage.getItem(HISTORY_STORAGE_KEY);
      if (!raw) return [];
      const parsed = JSON.parse(raw);
      return Array.isArray(parsed) ? parsed : [];
    } catch {
      return [];
    }
  }

  function saveHistory(items) {
    try {
      localStorage.setItem(
        HISTORY_STORAGE_KEY,
        JSON.stringify(items.slice(0, MAX_HISTORY_ITEMS))
      );
    } catch {
      // Ignore storage quota errors gracefully
    }
  }

  function addHistoryEntry(predictionResult, thumbnailUrl) {
    const items = loadHistory();
    const entry = {
      id: `${Date.now()}-${Math.random().toString(16).slice(2, 8)}`,
      thumbnail: thumbnailUrl,
      timestamp: new Date().toISOString(),
      result: predictionResult,
    };
    const updated = [entry, ...items].slice(0, MAX_HISTORY_ITEMS);
    saveHistory(updated);
    renderHistory(updated);
  }

  function renderHistory(items = loadHistory()) {
    elements.historyCountBadge.textContent = String(items.length);
    elements.clearHistoryBtn.disabled = items.length === 0;

    if (items.length === 0) {
      elements.historyGrid.innerHTML = "";
      elements.historyGrid.classList.add("hidden");
      elements.historyEmptyState.classList.remove("hidden");
      return;
    }

    elements.historyEmptyState.classList.add("hidden");
    elements.historyGrid.classList.remove("hidden");
    elements.historyGrid.innerHTML = "";

    items.forEach((item) => {
      const card = document.createElement("article");
      card.className = "history-card";
      card.tabIndex = 0;
      card.title = "Click to view full probability breakdown";

      const thumb = document.createElement("img");
      thumb.className = "history-thumb";
      thumb.src = item.thumbnail;
      thumb.alt = `${item.result.predicted_label} thumbnail`;

      const body = document.createElement("div");
      body.className = "history-card-body";

      const topRow = document.createElement("div");
      topRow.className = "history-card-top";

      const labelEl = document.createElement("span");
      labelEl.className = "history-label";
      const icon = window.PredictionRenderer ? window.PredictionRenderer.getIcon(item.result.predicted_label) : "";
      labelEl.textContent = `${icon} ${item.result.predicted_label}`.trim();

      const confEl = document.createElement("span");
      confEl.className = "history-conf";
      confEl.textContent = `${Number(item.result.confidence).toFixed(2)}%`;

      const timeEl = document.createElement("div");
      timeEl.className = "history-time";
      timeEl.textContent = formatTimestamp(item.timestamp);

      topRow.append(labelEl, confEl);
      body.append(topRow, timeEl);
      card.append(thumb, body);

      const inspectEntry = () => {
        window.PredictionRenderer.render(item.result);
        window.AppToast.show(
          `Loaded saved prediction: ${item.result.predicted_label} (${Number(item.result.confidence).toFixed(2)}%)`,
          "info"
        );
      };

      card.addEventListener("click", inspectEntry);
      card.addEventListener("keydown", (event) => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          inspectEntry();
        }
      });

      elements.historyGrid.appendChild(card);
    });
  }

  function formatTimestamp(isoString) {
    try {
      const date = new Date(isoString);
      return date.toLocaleString([], {
        month: "short",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit",
      });
    } catch {
      return "";
    }
  }

  function setPredictingState(active) {
    isPredicting = active;
    elements.predictBtn.disabled = active || !window.UploadManager.getSelectedFile();
    elements.clearCurrentBtn.disabled = active || !window.UploadManager.getSelectedFile();
    elements.predictSpinner.classList.toggle("hidden", !active);
    elements.predictBtnText.textContent = active ? "Predicting..." : "Predict Class";
  }

  function handleSelectionChange(hasFile) {
    if (!isPredicting) {
      elements.predictBtn.disabled = !hasFile;
      elements.clearCurrentBtn.disabled = !hasFile;
    }
  }

  async function runPrediction() {
    const file = window.UploadManager.getSelectedFile();
    if (!file || isPredicting) return;

    window.UploadManager.clearError();
    setPredictingState(true);
    window.PredictionRenderer.showLoading();

    const formData = new FormData();
    formData.append("image", file);

    try {
      const response = await fetch(window.APP_CONFIG.predictUrl, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();
      if (!response.ok || !data.success) {
        throw new Error(data.error || "Prediction failed. Please try again.");
      }

      window.PredictionRenderer.render(data);
      addHistoryEntry(data, window.UploadManager.getThumbnailUrl());
      window.AppToast.show(
        `Predicted: ${data.predicted_label} (${Number(data.confidence).toFixed(2)}%)`,
        "success"
      );
    } catch (error) {
      window.PredictionRenderer.reset();
      const message = error.message || "Unable to classify image.";
      window.UploadManager.showError(message);
      window.AppToast.show(message, "error");
    } finally {
      setPredictingState(false);
    }
  }

  function clearCurrent() {
    if (isPredicting) return;
    window.UploadManager.reset();
    window.PredictionRenderer.reset();
  }

  function openConfirmModal() {
    elements.confirmModal.classList.remove("hidden");
    elements.modalCancelBtn.focus();
  }

  function closeConfirmModal() {
    elements.confirmModal.classList.add("hidden");
  }

  function confirmClearHistory() {
    localStorage.removeItem(HISTORY_STORAGE_KEY);
    renderHistory([]);
    window.PredictionRenderer.reset();
    closeConfirmModal();
    window.AppToast.show("Prediction history cleared.", "success");
  }

  async function refreshHealthStatus() {
    try {
      const response = await fetch(window.APP_CONFIG.healthUrl);
      const data = await response.json();
      const ready = Boolean(data.model_loaded);
      elements.statusBadge.classList.toggle("status-ready", ready);
      elements.statusBadge.classList.toggle("status-error", !ready);
      elements.statusText.textContent = ready ? "Model Ready" : "Model Unavailable";
    } catch {
      elements.statusBadge.classList.remove("status-ready");
      elements.statusBadge.classList.add("status-error");
      elements.statusText.textContent = "Server Offline";
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    cacheElements();
    window.PredictionRenderer.init();
    window.UploadManager.init(handleSelectionChange);
    renderHistory();
    refreshHealthStatus();

    elements.predictBtn.addEventListener("click", runPrediction);
    elements.clearCurrentBtn.addEventListener("click", clearCurrent);
    elements.clearHistoryBtn.addEventListener("click", openConfirmModal);
    elements.modalCancelBtn.addEventListener("click", closeConfirmModal);
    elements.modalConfirmBtn.addEventListener("click", confirmClearHistory);

    elements.confirmModal.addEventListener("click", (event) => {
      if (event.target === elements.confirmModal) {
        closeConfirmModal();
      }
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && !elements.confirmModal.classList.contains("hidden")) {
        closeConfirmModal();
      }
    });
  });
})();
