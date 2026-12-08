/**
 * HomePrice AI — Frontend Controller
 * Handles mode switching, sample auto-fill, client-side validation,
 * Flask API integration (/api/predict), Chart.js visualization,
 * sessionStorage history management, and independent clear actions.
 */

(function () {
    "use strict";

    const HISTORY_STORAGE_KEY = "homeprice_ai_session_history_v1";
    const MAX_HISTORY_ITEMS = 50;

    // Dataset illustrative scales used solely to normalize bars in the visual profile chart.
    const DATASET_VISUAL_SCALES = {
        CRIM: 89.0,
        ZN: 100.0,
        INDUS: 30.0,
        CHAS: 1.0,
        NOX: 0.9,
        RM: 9.0,
        AGE: 100.0,
        DIS: 12.5,
        RAD: 24.0,
        TAX: 720.0,
        PTRATIO: 22.0,
        B: 400.0,
        LSTAT: 40.0,
    };

    const config = window.HOMEPRICE_CONFIG || { features: [], samples: {}, modelLoaded: false };
    const featureSpecs = config.features || [];
    const sampleProfiles = config.samples || {};

    let currentMode = "manual";
    let activeSampleKey = "";
    let featuresChart = null;
    let selectedModalEntry = null;

    // DOM Elements
    const appShell = document.getElementById("appShell");
    const desktopSidebarToggle = document.getElementById("desktopSidebarToggle");
    const mobileSidebarToggle = document.getElementById("mobileSidebarToggle");
    const mobileSidebarClose = document.getElementById("mobileSidebarClose");
    const sidebarBackdrop = document.getElementById("sidebarBackdrop");
    const navLinks = document.querySelectorAll(".sidebar-nav .nav-link");

    const currentDateLabel = document.getElementById("currentDateLabel");
    const sessionPredictionCount = document.getElementById("sessionPredictionCount");

    const modeManualBtn = document.getElementById("modeManualBtn");
    const modeSampleBtn = document.getElementById("modeSampleBtn");
    const sampleSelectorPanel = document.getElementById("sampleSelectorPanel");
    const sampleProfileSelect = document.getElementById("sampleProfileSelect");
    const sampleProfileMeta = document.getElementById("sampleProfileMeta");

    const predictionForm = document.getElementById("predictionForm");
    const formAlertBanner = document.getElementById("formAlertBanner");
    const formAlertMessage = document.getElementById("formAlertMessage");
    const resetFormBtn = document.getElementById("resetFormBtn");
    const predictSubmitBtn = document.getElementById("predictSubmitBtn");

    const resultEmptyState = document.getElementById("resultEmptyState");
    const resultActiveState = document.getElementById("resultActiveState");
    const resultSourceBadge = document.getElementById("resultSourceBadge");
    const predictedUsdDisplay = document.getElementById("predictedUsdDisplay");
    const predictedMedvDisplay = document.getElementById("predictedMedvDisplay");
    const predictedTimestampDisplay = document.getElementById("predictedTimestampDisplay");
    const summaryMedvInline = document.getElementById("summaryMedvInline");
    const submittedFeaturesChips = document.getElementById("submittedFeaturesChips");
    const makeAnotherPredictionBtn = document.getElementById("makeAnotherPredictionBtn");
    const clearPredictionBtn = document.getElementById("clearPredictionBtn");

    const clearHistoryBtn = document.getElementById("clearHistoryBtn");
    const confirmClearHistoryBtn = document.getElementById("confirmClearHistoryBtn");
    const historyEmptyState = document.getElementById("historyEmptyState");
    const historyTableWrapper = document.getElementById("historyTableWrapper");
    const predictionHistoryBody = document.getElementById("predictionHistoryBody");

    const modalTimestamp = document.getElementById("modalTimestamp");
    const modalPredictedUsd = document.getElementById("modalPredictedUsd");
    const modalPredictedMedv = document.getElementById("modalPredictedMedv");
    const modalProfileLabel = document.getElementById("modalProfileLabel");
    const modalFeatureGrid = document.getElementById("modalFeatureGrid");
    const modalLoadIntoFormBtn = document.getElementById("modalLoadIntoFormBtn");

    const detailsModalEl = document.getElementById("historyDetailsModal");
    const clearConfirmModalEl = document.getElementById("clearHistoryConfirmModal");
    const detailsModal = detailsModalEl ? new bootstrap.Modal(detailsModalEl) : null;
    const clearConfirmModal = clearConfirmModalEl ? new bootstrap.Modal(clearConfirmModalEl) : null;

    /* ----------------------------------------------------------------------
       Utilities
       ---------------------------------------------------------------------- */

    function formatCurrencyUSD(amount) {
        return new Intl.NumberFormat("en-US", {
            style: "currency",
            currency: "USD",
            maximumFractionDigits: 0,
        }).format(amount);
    }

    function formatDateHeader() {
        if (!currentDateLabel) return;
        const now = new Date();
        currentDateLabel.textContent = now.toLocaleDateString("en-US", {
            weekday: "short",
            month: "short",
            day: "numeric",
            year: "numeric",
        });
    }

    function formatTimestamp(dateObj) {
        return dateObj.toLocaleString("en-US", {
            month: "short",
            day: "numeric",
            year: "numeric",
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit",
        });
    }

    function initTooltips() {
        const tooltipTriggers = document.querySelectorAll('[data-bs-toggle="tooltip"]');
        tooltipTriggers.forEach((el) => {
            new bootstrap.Tooltip(el);
        });
    }

    function showFormAlert(message) {
        if (!formAlertBanner || !formAlertMessage) return;
        formAlertMessage.textContent = message;
        formAlertBanner.classList.remove("d-none");
    }

    function hideFormAlert() {
        if (!formAlertBanner) return;
        formAlertBanner.classList.add("d-none");
    }

    /* ----------------------------------------------------------------------
       Sidebar & Navigation
       ---------------------------------------------------------------------- */

    function initSidebar() {
        if (desktopSidebarToggle && appShell) {
            desktopSidebarToggle.addEventListener("click", () => {
                appShell.classList.toggle("sidebar-collapsed");
            });
        }

        function closeMobileSidebar() {
            if (appShell) appShell.classList.remove("sidebar-mobile-open");
        }

        if (mobileSidebarToggle && appShell) {
            mobileSidebarToggle.addEventListener("click", () => {
                appShell.classList.add("sidebar-mobile-open");
            });
        }

        if (mobileSidebarClose) {
            mobileSidebarClose.addEventListener("click", closeMobileSidebar);
        }

        if (sidebarBackdrop) {
            sidebarBackdrop.addEventListener("click", closeMobileSidebar);
        }

        navLinks.forEach((link) => {
            link.addEventListener("click", () => {
                navLinks.forEach((item) => item.classList.remove("active"));
                link.classList.add("active");
                closeMobileSidebar();
            });
        });
    }

    /* ----------------------------------------------------------------------
       Input Mode & Sample Population
       ---------------------------------------------------------------------- */

    function setInputMode(mode) {
        currentMode = mode;
        if (mode === "sample") {
            modeSampleBtn.classList.add("active");
            modeManualBtn.classList.remove("active");
            sampleSelectorPanel.classList.remove("d-none");
        } else {
            modeManualBtn.classList.add("active");
            modeSampleBtn.classList.remove("active");
            sampleSelectorPanel.classList.add("d-none");
        }
    }

    function populateFormValues(valuesObj) {
        featureSpecs.forEach((spec) => {
            const inputEl = document.getElementById(`field_${spec.name}`);
            if (!inputEl) return;
            if (Object.prototype.hasOwnProperty.call(valuesObj, spec.name)) {
                inputEl.value = valuesObj[spec.name];
                clearFieldError(spec.name);
            }
        });
        hideFormAlert();
    }

    function handleSampleSelection(sampleKey) {
        activeSampleKey = sampleKey;
        if (!sampleKey || !sampleProfiles[sampleKey]) {
            if (sampleProfileMeta) {
                sampleProfileMeta.textContent = "Select a profile above to auto-populate all 13 feature fields.";
            }
            return;
        }
        const profile = sampleProfiles[sampleKey];
        populateFormValues(profile.values);
        if (sampleProfileMeta) {
            sampleProfileMeta.textContent = profile.description;
        }
    }

    /* ----------------------------------------------------------------------
       Validation & Clear Form (Independent Action #1)
       ---------------------------------------------------------------------- */

    function setFieldError(featureName, message) {
        const inputEl = document.getElementById(`field_${featureName}`);
        const errEl = document.getElementById(`error_${featureName}`);
        if (inputEl) inputEl.classList.add("is-invalid");
        if (errEl) errEl.textContent = message;
    }

    function clearFieldError(featureName) {
        const inputEl = document.getElementById(`field_${featureName}`);
        const errEl = document.getElementById(`error_${featureName}`);
        if (inputEl) inputEl.classList.remove("is-invalid");
        if (errEl) errEl.textContent = "";
    }

    function validateSingleField(spec) {
        const inputEl = document.getElementById(`field_${spec.name}`);
        if (!inputEl) return { valid: false, value: null };

        const rawStr = String(inputEl.value).trim();
        if (rawStr === "") {
            setFieldError(spec.name, `${spec.name} is required.`);
            return { valid: false, value: null };
        }

        const numVal = Number(rawStr);
        if (!Number.isFinite(numVal)) {
            setFieldError(spec.name, `${spec.name} must be a valid finite number.`);
            return { valid: false, value: null };
        }

        if (spec.name === "CHAS" && numVal !== 0 && numVal !== 1) {
            setFieldError(spec.name, "CHAS must be 0 or 1.");
            return { valid: false, value: null };
        }

        if (spec.strictly_positive && numVal <= (spec.min ?? 0)) {
            setFieldError(spec.name, `${spec.name} must be greater than ${spec.min ?? 0}.`);
            return { valid: false, value: null };
        }

        if (spec.min !== null && spec.min !== undefined && numVal < spec.min) {
            setFieldError(spec.name, `${spec.name} must be >= ${spec.min}.`);
            return { valid: false, value: null };
        }

        if (spec.max !== null && spec.max !== undefined && numVal > spec.max) {
            setFieldError(spec.name, `${spec.name} must be <= ${spec.max}.`);
            return { valid: false, value: null };
        }

        clearFieldError(spec.name);
        return { valid: true, value: numVal };
    }

    function validateAndCollectFeatures() {
        const payload = {};
        let allValid = true;
        let firstInvalidEl = null;

        featureSpecs.forEach((spec) => {
            const check = validateSingleField(spec);
            if (!check.valid) {
                allValid = false;
                if (!firstInvalidEl) {
                    firstInvalidEl = document.getElementById(`field_${spec.name}`);
                }
            } else {
                payload[spec.name] = check.value;
            }
        });

        if (!allValid && firstInvalidEl) {
            firstInvalidEl.focus();
        }

        return { allValid, payload };
    }

    function clearFormInputs() {
        featureSpecs.forEach((spec) => {
            const inputEl = document.getElementById(`field_${spec.name}`);
            if (inputEl) inputEl.value = "";
            clearFieldError(spec.name);
        });
        if (sampleProfileSelect) {
            sampleProfileSelect.value = "";
        }
        activeSampleKey = "";
        if (sampleProfileMeta) {
            sampleProfileMeta.textContent = "Select a profile above to auto-populate all 13 feature fields.";
        }
        hideFormAlert();
    }

    /* ----------------------------------------------------------------------
       Prediction Result Rendering & Clear Prediction (Independent Action #2)
       ---------------------------------------------------------------------- */

    function renderFeatureChart(featuresObj) {
        const canvas = document.getElementById("submittedFeaturesChart");
        if (!canvas || typeof Chart === "undefined") return;

        const labels = featureSpecs.map((spec) => spec.name);
        const rawValues = labels.map((name) => featuresObj[name]);
        const normalizedValues = labels.map((name) => {
            const scale = DATASET_VISUAL_SCALES[name] || 100;
            const pct = (featuresObj[name] / scale) * 100;
            return Math.min(Math.max(pct, 2), 100);
        });

        if (featuresChart) {
            featuresChart.destroy();
            featuresChart = null;
        }

        featuresChart = new Chart(canvas.getContext("2d"), {
            type: "bar",
            data: {
                labels,
                datasets: [
                    {
                        label: "Relative Scale (%)",
                        data: normalizedValues,
                        backgroundColor: labels.map((_, idx) =>
                            idx % 2 === 0 ? "rgba(32, 199, 183, 0.78)" : "rgba(100, 140, 255, 0.78)"
                        ),
                        borderColor: labels.map((_, idx) =>
                            idx % 2 === 0 ? "#20C7B7" : "#648CFF"
                        ),
                        borderWidth: 1,
                        borderRadius: 5,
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
                        backgroundColor: "#101827",
                        borderColor: "rgba(32, 199, 183, 0.35)",
                        borderWidth: 1,
                        titleColor: "#F7F9FC",
                        bodyColor: "#A8B3C7",
                        callbacks: {
                            label: (ctx) => {
                                const rawVal = rawValues[ctx.dataIndex];
                                return `Submitted value: ${rawVal}`;
                            },
                        },
                    },
                },
                scales: {
                    x: {
                        display: false,
                        max: 105,
                    },
                    y: {
                        grid: { display: false },
                        ticks: {
                            color: "#A8B3C7",
                            font: { size: 10, weight: "600" },
                        },
                    },
                },
            },
        });
    }

    function renderFeatureChips(featuresObj) {
        if (!submittedFeaturesChips) return;
        submittedFeaturesChips.innerHTML = "";
        featureSpecs.forEach((spec) => {
            const chip = document.createElement("div");
            chip.className = "feature-chip";

            const nameSpan = document.createElement("span");
            nameSpan.className = "feature-chip-name";
            nameSpan.textContent = spec.name;

            const valSpan = document.createElement("span");
            valSpan.className = "feature-chip-val";
            valSpan.textContent = String(featuresObj[spec.name]);

            chip.appendChild(nameSpan);
            chip.appendChild(valSpan);
            submittedFeaturesChips.appendChild(chip);
        });
    }

    function displayPredictionResult(entry) {
        if (!resultEmptyState || !resultActiveState) return;
        resultEmptyState.classList.add("d-none");
        resultActiveState.classList.remove("d-none");

        predictedUsdDisplay.textContent = formatCurrencyUSD(entry.predicted_value_usd);
        predictedMedvDisplay.textContent = entry.prediction.toFixed(2);
        summaryMedvInline.textContent = entry.prediction.toFixed(2);
        predictedTimestampDisplay.textContent = entry.timestampDisplay;
        resultSourceBadge.textContent = entry.profileLabel;

        renderFeatureChart(entry.features);
        renderFeatureChips(entry.features);
    }

    function clearPredictionResult() {
        if (featuresChart) {
            featuresChart.destroy();
            featuresChart = null;
        }
        if (submittedFeaturesChips) {
            submittedFeaturesChips.innerHTML = "";
        }
        if (resultActiveState) resultActiveState.classList.add("d-none");
        if (resultEmptyState) resultEmptyState.classList.remove("d-none");
    }

    /* ----------------------------------------------------------------------
       Session History & Clear History (Independent Action #3)
       ---------------------------------------------------------------------- */

    function loadHistoryFromSession() {
        try {
            const raw = sessionStorage.getItem(HISTORY_STORAGE_KEY);
            if (!raw) return [];
            const parsed = JSON.parse(raw);
            return Array.isArray(parsed) ? parsed : [];
        } catch (_err) {
            return [];
        }
    }

    function saveHistoryToSession(entries) {
        try {
            sessionStorage.setItem(HISTORY_STORAGE_KEY, JSON.stringify(entries));
        } catch (_err) {
            // Ignore storage quota issues cleanly
        }
    }

    function updateHistoryUI() {
        const entries = loadHistoryFromSession();
        if (sessionPredictionCount) {
            sessionPredictionCount.textContent = String(entries.length);
        }

        if (clearHistoryBtn) {
            clearHistoryBtn.disabled = entries.length === 0;
        }

        if (entries.length === 0) {
            if (historyEmptyState) historyEmptyState.classList.remove("d-none");
            if (historyTableWrapper) historyTableWrapper.classList.add("d-none");
            if (predictionHistoryBody) predictionHistoryBody.innerHTML = "";
            return;
        }

        if (historyEmptyState) historyEmptyState.classList.add("d-none");
        if (historyTableWrapper) historyTableWrapper.classList.remove("d-none");
        if (!predictionHistoryBody) return;

        predictionHistoryBody.innerHTML = "";
        entries.forEach((entry) => {
            const tr = document.createElement("tr");

            const tdTime = document.createElement("td");
            tdTime.className = "small text-secondary-custom text-nowrap";
            tdTime.textContent = entry.timestampDisplay;

            const tdMode = document.createElement("td");
            const badge = document.createElement("span");
            badge.className = entry.mode === "sample" ? "badge-soft-blue" : "badge-soft-teal";
            badge.textContent = entry.profileLabel;
            tdMode.appendChild(badge);

            const tdHighlights = document.createElement("td");
            tdHighlights.className = "small text-secondary-custom";
            tdHighlights.textContent = `RM: ${entry.features.RM} · CRIM: ${entry.features.CRIM} · LSTAT: ${entry.features.LSTAT}%`;

            const tdMedv = document.createElement("td");
            tdMedv.className = "fw-semibold text-gold";
            tdMedv.textContent = entry.prediction.toFixed(2);

            const tdUsd = document.createElement("td");
            tdUsd.className = "fw-bold text-white-custom";
            tdUsd.textContent = formatCurrencyUSD(entry.predicted_value_usd);

            const tdAction = document.createElement("td");
            tdAction.className = "text-end";
            const viewBtn = document.createElement("button");
            viewBtn.type = "button";
            viewBtn.className = "btn btn-sm btn-outline-slate";
            viewBtn.innerHTML = '<i class="bi bi-eye me-1"></i>View Details';
            viewBtn.addEventListener("click", () => openHistoryDetailsModal(entry));
            tdAction.appendChild(viewBtn);

            tr.appendChild(tdTime);
            tr.appendChild(tdMode);
            tr.appendChild(tdHighlights);
            tr.appendChild(tdMedv);
            tr.appendChild(tdUsd);
            tr.appendChild(tdAction);
            predictionHistoryBody.appendChild(tr);
        });
    }

    function addPredictionToHistory(entry) {
        const entries = loadHistoryFromSession();
        entries.unshift(entry);
        if (entries.length > MAX_HISTORY_ITEMS) {
            entries.length = MAX_HISTORY_ITEMS;
        }
        saveHistoryToSession(entries);
        updateHistoryUI();
    }

    function openHistoryDetailsModal(entry) {
        if (!detailsModal) return;
        selectedModalEntry = entry;

        modalTimestamp.textContent = entry.timestampDisplay;
        modalPredictedUsd.textContent = formatCurrencyUSD(entry.predicted_value_usd);
        modalPredictedMedv.textContent = entry.prediction.toFixed(2);
        modalProfileLabel.textContent = entry.profileLabel;

        modalFeatureGrid.innerHTML = "";
        featureSpecs.forEach((spec) => {
            const col = document.createElement("div");
            col.className = "col-6 col-md-4";

            const card = document.createElement("div");
            card.className = "modal-feature-item";

            const labelEl = document.createElement("div");
            labelEl.className = "xsmall text-secondary-custom";
            labelEl.textContent = `${spec.name} (${spec.short_label})`;

            const valEl = document.createElement("div");
            valEl.className = "fw-bold text-white-custom";
            valEl.textContent = String(entry.features[spec.name]);

            card.appendChild(labelEl);
            card.appendChild(valEl);
            col.appendChild(card);
            modalFeatureGrid.appendChild(col);
        });

        detailsModal.show();
    }

    function clearPredictionHistory() {
        try {
            sessionStorage.removeItem(HISTORY_STORAGE_KEY);
        } catch (_err) {
            // Ignore storage errors
        }
        updateHistoryUI();
    }

    /* ----------------------------------------------------------------------
       API Submission
       ---------------------------------------------------------------------- */

    function setSubmitLoading(isLoading) {
        if (!predictSubmitBtn) return;
        const labelSpan = predictSubmitBtn.querySelector(".btn-label");
        const spinnerSpan = predictSubmitBtn.querySelector(".btn-spinner");

        predictSubmitBtn.disabled = isLoading || !config.modelLoaded;
        if (labelSpan) labelSpan.classList.toggle("d-none", isLoading);
        if (spinnerSpan) spinnerSpan.classList.toggle("d-none", !isLoading);
    }

    async function handleFormSubmit(event) {
        event.preventDefault();
        hideFormAlert();

        const { allValid, payload } = validateAndCollectFeatures();
        if (!allValid) {
            showFormAlert("Please fix the validation errors in the highlighted fields before predicting.");
            return;
        }

        setSubmitLoading(true);
        try {
            const response = await fetch("/api/predict", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    Accept: "application/json",
                },
                body: JSON.stringify(payload),
            });

            const data = await response.json().catch(() => null);
            if (!response.ok || !data || !data.success) {
                const msg =
                    (data && data.error && data.error.message) ||
                    "Prediction request failed. Please verify your inputs and try again.";
                showFormAlert(msg);
                return;
            }

            const now = new Date();
            let profileLabel = "Manual Input";
            if (currentMode === "sample" && activeSampleKey && sampleProfiles[activeSampleKey]) {
                profileLabel = sampleProfiles[activeSampleKey].name;
            }

            const entry = {
                id: `${now.getTime()}-${Math.random().toString(36).slice(2, 7)}`,
                timestampIso: now.toISOString(),
                timestampDisplay: formatTimestamp(now),
                mode: currentMode,
                profileLabel,
                prediction: Number(data.prediction),
                predicted_value_usd: Number(data.predicted_value_usd),
                features: payload,
            };

            displayPredictionResult(entry);
            addPredictionToHistory(entry);
        } catch (_err) {
            showFormAlert("Network error while contacting the prediction service. Please try again.");
        } finally {
            setSubmitLoading(false);
        }
    }

    /* ----------------------------------------------------------------------
       Initialization & Event Binding
       ---------------------------------------------------------------------- */

    function initEvents() {
        if (modeManualBtn) {
            modeManualBtn.addEventListener("click", () => setInputMode("manual"));
        }
        if (modeSampleBtn) {
            modeSampleBtn.addEventListener("click", () => setInputMode("sample"));
        }
        if (sampleProfileSelect) {
            sampleProfileSelect.addEventListener("change", (e) => {
                handleSampleSelection(e.target.value);
            });
        }

        featureSpecs.forEach((spec) => {
            const inputEl = document.getElementById(`field_${spec.name}`);
            if (!inputEl) return;
            inputEl.addEventListener("input", () => validateSingleField(spec));
            inputEl.addEventListener("change", () => validateSingleField(spec));
        });

        if (predictionForm) {
            predictionForm.addEventListener("submit", handleFormSubmit);
        }

        // Independent Action #1: Clear Form
        if (resetFormBtn) {
            resetFormBtn.addEventListener("click", clearFormInputs);
        }

        // Independent Action #2: Clear Prediction
        if (clearPredictionBtn) {
            clearPredictionBtn.addEventListener("click", clearPredictionResult);
        }

        if (makeAnotherPredictionBtn) {
            makeAnotherPredictionBtn.addEventListener("click", () => {
                const section = document.getElementById("price-prediction");
                if (section) section.scrollIntoView({ behavior: "smooth" });
                const firstInput = document.getElementById("field_CRIM");
                if (firstInput) firstInput.focus();
            });
        }

        // Independent Action #3: Clear History (with confirmation modal)
        if (clearHistoryBtn && clearConfirmModal) {
            clearHistoryBtn.addEventListener("click", () => {
                clearConfirmModal.show();
            });
        }

        if (confirmClearHistoryBtn && clearConfirmModal) {
            confirmClearHistoryBtn.addEventListener("click", () => {
                clearPredictionHistory();
                clearConfirmModal.hide();
            });
        }

        if (modalLoadIntoFormBtn && detailsModal) {
            modalLoadIntoFormBtn.addEventListener("click", () => {
                if (!selectedModalEntry) return;
                setInputMode("manual");
                populateFormValues(selectedModalEntry.features);
                detailsModal.hide();
                const section = document.getElementById("price-prediction");
                if (section) section.scrollIntoView({ behavior: "smooth" });
            });
        }
    }

    document.addEventListener("DOMContentLoaded", () => {
        formatDateHeader();
        initTooltips();
        initSidebar();
        initEvents();
        updateHistoryUI();
    });
})();
