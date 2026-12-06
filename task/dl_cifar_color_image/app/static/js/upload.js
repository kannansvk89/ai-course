/**
 * Handles drag-and-drop image selection, client-side validation,
 * preview rendering, and thumbnail generation for session history.
 */
window.UploadManager = (() => {
  const ALLOWED_EXTENSIONS = new Set(["png", "jpg", "jpeg", "webp"]);
  const ALLOWED_MIME_TYPES = new Set(["image/png", "image/jpeg", "image/webp"]);

  let selectedFile = null;
  let currentPreviewDataUrl = null;
  let currentThumbnailDataUrl = null;
  let onSelectionChangeCallback = null;

  const elements = {
    dropZone: null,
    fileInput: null,
    dropZoneEmpty: null,
    previewWrapper: null,
    imagePreview: null,
    tensorCanvas: null,
    previewFilename: null,
    previewDetails: null,
    uploadError: null,
  };

  function init(onSelectionChange) {
    onSelectionChangeCallback = onSelectionChange;
    elements.dropZone = document.getElementById("drop-zone");
    elements.fileInput = document.getElementById("file-input");
    elements.dropZoneEmpty = document.getElementById("drop-zone-empty");
    elements.previewWrapper = document.getElementById("preview-wrapper");
    elements.imagePreview = document.getElementById("image-preview");
    elements.tensorCanvas = document.getElementById("tensor-preview-canvas");
    elements.previewFilename = document.getElementById("preview-filename");
    elements.previewDetails = document.getElementById("preview-details");
    elements.uploadError = document.getElementById("upload-error");

    bindEvents();
  }

  function bindEvents() {
    elements.dropZone.addEventListener("click", () => {
      elements.fileInput.click();
    });

    elements.dropZone.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        elements.fileInput.click();
      }
    });

    elements.fileInput.addEventListener("change", (event) => {
      const file = event.target.files && event.target.files[0];
      if (file) {
        handleFile(file);
      }
    });

    ["dragenter", "dragover"].forEach((eventName) => {
      elements.dropZone.addEventListener(eventName, (event) => {
        event.preventDefault();
        event.stopPropagation();
        elements.dropZone.classList.add("drag-over");
      });
    });

    ["dragleave", "drop"].forEach((eventName) => {
      elements.dropZone.addEventListener(eventName, (event) => {
        event.preventDefault();
        event.stopPropagation();
        elements.dropZone.classList.remove("drag-over");
      });
    });

    elements.dropZone.addEventListener("drop", (event) => {
      const files = event.dataTransfer && event.dataTransfer.files;
      if (files && files.length > 0) {
        handleFile(files[0]);
      }
    });
  }

  function showError(message) {
    elements.uploadError.textContent = message;
    elements.uploadError.classList.remove("hidden");
  }

  function clearError() {
    elements.uploadError.textContent = "";
    elements.uploadError.classList.add("hidden");
  }

  function validateFile(file) {
    const name = file.name || "";
    const ext = name.includes(".") ? name.split(".").pop().toLowerCase() : "";

    if (!ALLOWED_EXTENSIONS.has(ext)) {
      return `Unsupported file format ".${ext || "unknown"}". Please upload PNG, JPG, JPEG, or WEBP.`;
    }

    if (file.type && !ALLOWED_MIME_TYPES.has(file.type)) {
      return "Invalid image MIME type. Only PNG, JPG, JPEG, and WEBP images are supported.";
    }

    if (file.size <= 0) {
      return "The selected file is empty.";
    }

    if (file.size > window.APP_CONFIG.maxUploadBytes) {
      return `File size (${formatBytes(file.size)}) exceeds the ${window.APP_CONFIG.maxUploadMb} MB limit.`;
    }

    return null;
  }

  function handleFile(file) {
    clearError();
    const validationError = validateFile(file);
    if (validationError) {
      reset();
      showError(validationError);
      if (window.AppToast) {
        window.AppToast.show(validationError, "error");
      }
      return;
    }

    const reader = new FileReader();
    reader.onload = (loadEvent) => {
      const dataUrl = loadEvent.target.result;
      const img = new Image();

      img.onload = () => {
        selectedFile = file;
        currentPreviewDataUrl = dataUrl;
        currentThumbnailDataUrl = createThumbnailDataUrl(img, 96);
        renderTensorPreview(img);

        elements.imagePreview.src = dataUrl;
        elements.previewFilename.textContent = file.name;
        elements.previewDetails.textContent = `${img.naturalWidth}×${img.naturalHeight}px · ${formatBytes(file.size)}`;

        elements.dropZoneEmpty.classList.add("hidden");
        elements.previewWrapper.classList.remove("hidden");

        if (typeof onSelectionChangeCallback === "function") {
          onSelectionChangeCallback(true);
        }
      };

      img.onerror = () => {
        reset();
        const msg = "Could not decode this image. The file may be corrupted.";
        showError(msg);
        if (window.AppToast) {
          window.AppToast.show(msg, "error");
        }
      };

      img.src = dataUrl;
    };

    reader.onerror = () => {
      reset();
      showError("Failed to read the selected file.");
    };

    reader.readAsDataURL(file);
  }

  function createThumbnailDataUrl(img, maxDim) {
    const canvas = document.createElement("canvas");
    const scale = Math.min(maxDim / img.naturalWidth, maxDim / img.naturalHeight, 1);
    const width = Math.max(1, Math.round(img.naturalWidth * scale));
    const height = Math.max(1, Math.round(img.naturalHeight * scale));
    canvas.width = width;
    canvas.height = height;

    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "#131B2E";
    ctx.fillRect(0, 0, width, height);
    ctx.drawImage(img, 0, 0, width, height);
    return canvas.toDataURL("image/jpeg", 0.78);
  }

  function renderTensorPreview(img) {
    if (!elements.tensorCanvas) return;
    const ctx = elements.tensorCanvas.getContext("2d");
    ctx.fillStyle = "#FFFFFF";
    ctx.fillRect(0, 0, 32, 32);
    ctx.drawImage(img, 0, 0, 32, 32);
  }

  function formatBytes(bytes) {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  }

  function reset() {
    selectedFile = null;
    currentPreviewDataUrl = null;
    currentThumbnailDataUrl = null;
    elements.fileInput.value = "";
    elements.imagePreview.removeAttribute("src");
    if (elements.tensorCanvas) {
      const ctx = elements.tensorCanvas.getContext("2d");
      ctx.clearRect(0, 0, 32, 32);
    }
    elements.previewFilename.textContent = "";
    elements.previewDetails.textContent = "";
    elements.previewWrapper.classList.add("hidden");
    elements.dropZoneEmpty.classList.remove("hidden");
    clearError();

    if (typeof onSelectionChangeCallback === "function") {
      onSelectionChangeCallback(false);
    }
  }

  return {
    init,
    reset,
    showError,
    clearError,
    getSelectedFile: () => selectedFile,
    getThumbnailUrl: () => currentThumbnailDataUrl,
    getPreviewUrl: () => currentPreviewDataUrl,
  };
})();
