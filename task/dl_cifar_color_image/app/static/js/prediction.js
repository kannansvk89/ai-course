/**
 * Handles prediction result rendering, loading states,
 * class icons, top-3 cards, and Chart.js + fallback probability visualization.
 */
window.PredictionRenderer = (() => {
  const CLASS_ICONS = {
    Airplane: "✈️",
    Automobile: "🚗",
    Bird: "🐦",
    Cat: "🐱",
    Deer: "🦌",
    Dog: "🐶",
    Frog: "🐸",
    Horse: "🐴",
    Ship: "🚢",
    Truck: "🚚",
  };

  let probabilityChart = null;

  const elements = {
    emptyState: null,
    loadingState: null,
    resultContent: null,
    stateTag: null,
    predictedIcon: null,
    predictedLabel: null,
    predictedClassId: null,
    predictedConfidence: null,
    confidenceFill: null,
    topPredictionsList: null,
    chartCanvasWrap: null,
    chartCanvas: null,
    probabilityBars: null,
  };

  function getIcon(label) {
    return CLASS_ICONS[label] || "🖼️";
  }

  function init() {
    elements.emptyState = document.getElementById("result-empty-state");
    elements.loadingState = document.getElementById("result-loading-state");
    elements.resultContent = document.getElementById("result-content");
    elements.stateTag = document.getElementById("result-state-tag");
    elements.predictedIcon = document.getElementById("predicted-icon");
    elements.predictedLabel = document.getElementById("predicted-label");
    elements.predictedClassId = document.getElementById("predicted-class-id");
    elements.predictedConfidence = document.getElementById("predicted-confidence");
    elements.confidenceFill = document.getElementById("confidence-meter-fill");
    elements.topPredictionsList = document.getElementById("top-predictions-list");
    elements.chartCanvasWrap = document.getElementById("chart-canvas-wrap");
    elements.chartCanvas = document.getElementById("probability-chart");
    elements.probabilityBars = document.getElementById("probability-bars");
  }

  function showLoading() {
    elements.emptyState.classList.add("hidden");
    elements.resultContent.classList.add("hidden");
    elements.loadingState.classList.remove("hidden");
    elements.stateTag.textContent = "Classifying...";
    elements.stateTag.classList.remove("active");
  }

  function reset() {
    elements.loadingState.classList.add("hidden");
    elements.resultContent.classList.add("hidden");
    elements.emptyState.classList.remove("hidden");
    elements.stateTag.textContent = "Awaiting Input";
    elements.stateTag.classList.remove("active");
    elements.confidenceFill.style.width = "0%";
    elements.topPredictionsList.innerHTML = "";
    elements.probabilityBars.innerHTML = "";
    if (probabilityChart) {
      probabilityChart.destroy();
      probabilityChart = null;
    }
    elements.chartCanvasWrap.classList.add("hidden");
  }

  function render(result) {
    elements.loadingState.classList.add("hidden");
    elements.emptyState.classList.add("hidden");
    elements.resultContent.classList.remove("hidden");

    elements.stateTag.textContent = "Classification Complete";
    elements.stateTag.classList.add("active");

    if (elements.predictedIcon) {
      elements.predictedIcon.textContent = getIcon(result.predicted_label);
    }
    elements.predictedLabel.textContent = result.predicted_label;
    elements.predictedClassId.textContent = `Class #${result.predicted_class_id}`;
    elements.predictedConfidence.textContent = `${Number(result.confidence).toFixed(2)}%`;

    requestAnimationFrame(() => {
      elements.confidenceFill.style.width = `${Math.min(100, Math.max(0, result.confidence))}%`;
    });

    renderTopPredictions(result.top_predictions || []);
    renderDistribution(result.class_probabilities || [], result.predicted_class_id);
  }

  function renderTopPredictions(topList) {
    elements.topPredictionsList.innerHTML = "";
    topList.forEach((item, index) => {
      const card = document.createElement("div");
      card.className = `top-pred-card${index === 0 ? " rank-1" : ""}`;

      const rankEl = document.createElement("span");
      rankEl.className = "top-pred-rank";
      rankEl.textContent = `#${index + 1} Match`;

      const labelEl = document.createElement("span");
      labelEl.className = "top-pred-label";
      labelEl.textContent = `${getIcon(item.label)} ${item.label}`;

      const confEl = document.createElement("span");
      confEl.className = "top-pred-conf";
      confEl.textContent = `${Number(item.confidence).toFixed(2)}%`;

      card.append(rankEl, labelEl, confEl);
      elements.topPredictionsList.appendChild(card);
    });
  }

  function renderDistribution(classProbs, topClassId) {
    const sorted = [...classProbs].sort((a, b) => b.confidence - a.confidence);

    if (typeof window.Chart === "function" && elements.chartCanvas) {
      elements.probabilityBars.classList.add("hidden");
      elements.chartCanvasWrap.classList.remove("hidden");
      renderChartJs(sorted, topClassId);
      return;
    }

    elements.chartCanvasWrap.classList.add("hidden");
    elements.probabilityBars.classList.remove("hidden");
    renderProbabilityBars(sorted, topClassId);
  }

  function renderChartJs(sorted, topClassId) {
    if (probabilityChart) {
      probabilityChart.destroy();
    }

    const labels = sorted.map((entry) => `${getIcon(entry.label)} ${entry.label}`);
    const values = sorted.map((entry) => Number(entry.confidence));
    const colors = sorted.map((entry) =>
      entry.class_id === topClassId ? "#20C9A6" : "rgba(124, 92, 252, 0.78)"
    );

    probabilityChart = new window.Chart(elements.chartCanvas.getContext("2d"), {
      type: "bar",
      data: {
        labels,
        datasets: [
          {
            label: "Confidence (%)",
            data: values,
            backgroundColor: colors,
            borderRadius: 6,
            borderSkipped: false,
            barThickness: 16,
          },
        ],
      },
      options: {
        indexAxis: "y",
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            backgroundColor: "#182338",
            titleColor: "#F8FAFC",
            bodyColor: "#38BDF8",
            borderColor: "rgba(148, 163, 184, 0.25)",
            borderWidth: 1,
            callbacks: {
              label: (ctx) => ` ${Number(ctx.parsed.x).toFixed(2)}%`,
            },
          },
        },
        scales: {
          x: {
            min: 0,
            max: 100,
            grid: { color: "rgba(148, 163, 184, 0.1)" },
            ticks: {
              color: "#94A3B8",
              font: { size: 11 },
              callback: (val) => `${val}%`,
            },
          },
          y: {
            grid: { display: false },
            ticks: {
              color: "#F8FAFC",
              font: { size: 12, weight: "600" },
            },
          },
        },
      },
    });
  }

  function renderProbabilityBars(sorted, topClassId) {
    elements.probabilityBars.innerHTML = "";

    sorted.forEach((entry) => {
      const row = document.createElement("div");
      row.className = `prob-row${entry.class_id === topClassId ? " is-top" : ""}`;

      const labelEl = document.createElement("span");
      labelEl.className = "prob-label";
      labelEl.textContent = `${getIcon(entry.label)} ${entry.label}`;

      const trackEl = document.createElement("div");
      trackEl.className = "prob-track";

      const fillEl = document.createElement("div");
      fillEl.className = "prob-fill";
      fillEl.style.width = "0%";
      trackEl.appendChild(fillEl);

      const pctEl = document.createElement("span");
      pctEl.className = "prob-pct";
      pctEl.textContent = `${Number(entry.confidence).toFixed(2)}%`;

      row.append(labelEl, trackEl, pctEl);
      elements.probabilityBars.appendChild(row);

      requestAnimationFrame(() => {
        fillEl.style.width = `${Math.min(100, Math.max(0, entry.confidence))}%`;
      });
    });
  }

  return {
    init,
    showLoading,
    render,
    reset,
    getIcon,
  };
})();
