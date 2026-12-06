# VisionAI — CIFAR-10 Color Image Classification Web App

A production-ready Flask + TensorFlow/Keras web application that classifies color images into the **10 CIFAR-10 classes** (`Airplane`, `Automobile`, `Bird`, `Cat`, `Deer`, `Dog`, `Frog`, `Horse`, `Ship`, `Truck`) using the pre-trained `cifar10.intelligence1.h5` model from `Colour_Image_classfication.ipynb`.

---

## Features

- **Pre-trained Keras Model Integration**: Loads `models/cifar10.intelligence1.h5` once at application startup via `ModelService` (thread-safe, zero per-request reload overhead).
- **Notebook-Aligned Preprocessing**: Converts uploaded images cleanly to RGB (with EXIF orientation correction and transparent alpha compositing), resizes to `32×32`, normalizes pixel intensities by `/ 255.0`, and reshapes to `(1, 32, 32, 3)` `float32`.
- **Interactive Dark-Theme SaaS UI**:
  - Drag-and-drop and click-to-browse upload supporting `PNG`, `JPG`, `JPEG`, and `WEBP` (max 5 MB).
  - Live image preview with resolution and file-size metadata.
  - Real-time prediction card showing the predicted class, confidence percentage, Top-3 predictions, and an animated 10-class probability distribution chart.
  - Browser-side session history (`localStorage`) displaying thumbnails, predicted classes, confidence, and timestamps (most recent first), clickable to re-inspect past predictions.
  - Separate **Clear Current** and **Clear History** actions with a confirmation modal.
- **Security & Robustness**: File extension + Pillow magic-byte verification, decompression-bomb protection, filename sanitization (`secure_filename`), configurable payload limits, security headers, and rotating file logs without leaking stack traces.

---

## Technology Stack

- **Backend**: Python 3.10+, Flask 3, TensorFlow / Keras, NumPy, Pillow, python-dotenv
- **Production WSGI**: Gunicorn (Linux / Docker / Render / Railway / AWS EC2), Waitress (Windows)
- **Frontend**: Semantic HTML5, modern responsive CSS3, modular vanilla JavaScript
- **Testing**: `pytest`
- **Containerization**: Docker & Docker Compose

---

## Project Folder Structure

```text
.
├── app/
│   ├── __init__.py               # Flask app factory, logging, error handlers, security headers
│   ├── config.py                 # Environment configs & CIFAR-10 class definitions
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── main_routes.py        # GET /
│   │   └── prediction_routes.py  # GET /health, POST /api/predict
│   ├── services/
│   │   ├── __init__.py
│   │   ├── model_service.py      # Singleton-style Keras model loader & inference
│   │   └── prediction_service.py # Probability formatting & Top-3 ranking
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── image_preprocessor.py # 32x32 RGB / 255.0 preprocessing pipeline
│   │   └── validators.py         # Upload extension, size, & Pillow integrity checks
│   ├── templates/
│   │   ├── base.html
│   │   ├── index.html
│   │   └── components/           # Header, upload panel, result panel, history, modal
│   └── static/
│       ├── css/style.css
│       └── js/
│           ├── app.js
│           ├── upload.js
│           └── prediction.js
├── models/
│   └── cifar10.intelligence1.h5  # Trained CIFAR-10 Keras model
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_preprocessing.py
│   ├── test_prediction.py
│   └── test_routes.py
├── logs/
├── .env.example
├── .gitignore
├── config.py
├── requirements.txt
├── run.py
├── wsgi.py
├── gunicorn.conf.py
├── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## Prerequisites

- Python **3.10+**
- `pip`
- Pre-trained model file at `models/cifar10.intelligence1.h5` (already included)
- Optional: Docker & Docker Compose for containerized deployment

---

## Setup & Installation

### 1. Create and Activate a Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env` and update `SECRET_KEY` for production:

```bash
cp .env.example .env
```

Key environment variables:
- `MODEL_PATH` — path to the `.h5` model (default: `models/cifar10.intelligence1.h5`)
- `MAX_CONTENT_LENGTH` — upload size limit in bytes (default: `5242880` = 5 MB)
- `FLASK_ENV` — `development` or `production`
- `SECRET_KEY` — cryptographic secret key for Flask

---

## Running Locally

### Development Mode
```bash
python run.py
```
Then open `http://127.0.0.1:5000` in your browser.

### Windows Production WSGI (Waitress)
```powershell
$env:FLASK_ENV="production"
python run.py
```

---

## Running Tests

Execute the automated `pytest` suite:

```bash
pytest -v
```

Tests cover preprocessing tensor shapes/normalization, alpha & grayscale handling, upload validation (unsupported types, corrupted streams, oversized payloads, path traversal filenames), `/health` readiness states, `/api/predict` JSON schema, and real `cifar10.intelligence1.h5` model loading & inference.

---

## Production Deployment

### Gunicorn (Linux / AWS EC2 / Render / Railway)

```bash
gunicorn -c gunicorn.conf.py wsgi:application
```

- **Render / Railway Start Command**: `gunicorn -c gunicorn.conf.py wsgi:application`
- Ensure `models/cifar10.intelligence1.h5` is committed or mounted at `MODEL_PATH`.

### Docker & Docker Compose

Build and start with Docker Compose:

```bash
docker compose up --build -d
```

Or build and run directly with Docker:

```bash
docker build -t visionai-cifar10 .
docker run -d -p 5000:5000 --name visionai visionai-cifar10
```

---

## API Documentation

### `GET /`
Renders the VisionAI web interface.

### `GET /health`
Returns application health and model readiness.

**Response (`200 OK` when ready, `503 Service Unavailable` when degraded):**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "model_name": "cifar10.intelligence1.h5",
  "input_shape": [null, 32, 32, 3],
  "output_classes": 10,
  "classes": ["Airplane", "Automobile", "Bird", "Cat", "Deer", "Dog", "Frog", "Horse", "Ship", "Truck"]
}
```

### `POST /api/predict`
Accepts `multipart/form-data` with field `image` (`PNG`, `JPG`, `JPEG`, or `WEBP`, max 5 MB).

**Success Response (`200 OK`):**
```json
{
  "success": true,
  "predicted_class_id": 9,
  "predicted_label": "Truck",
  "confidence": 85.0,
  "top_predictions": [
    {"class_id": 9, "label": "Truck", "confidence": 85.0},
    {"class_id": 1, "label": "Automobile", "confidence": 5.0},
    {"class_id": 8, "label": "Ship", "confidence": 2.0}
  ],
  "probabilities": {
    "Airplane": 0.01,
    "Automobile": 0.05,
    "Bird": 0.01,
    "Cat": 0.01,
    "Deer": 0.01,
    "Dog": 0.01,
    "Frog": 0.01,
    "Horse": 0.02,
    "Ship": 0.02,
    "Truck": 0.85
  },
  "class_probabilities": [
    {"class_id": 0, "label": "Airplane", "probability": 0.01, "confidence": 1.0}
  ]
}
```

**Error Responses (`400`, `413`, `503`, `500`):**
```json
{
  "success": false,
  "error": "Unsupported file type '.txt'. Allowed formats: JPEG, JPG, PNG, WEBP."
}
```

---

## Troubleshooting

- **`Model is currently unavailable (503)`**: Verify `models/cifar10.intelligence1.h5` exists or set `MODEL_PATH` in `.env`.
- **`File exceeds the maximum allowed size`**: Increase `MAX_CONTENT_LENGTH` in `.env` (default 5 MB).
- **High memory under Gunicorn**: Keep `WORKERS=1` with `THREADS=4` and `preload_app=True` (already configured in `gunicorn.conf.py`) so TensorFlow shares model memory cleanly.
