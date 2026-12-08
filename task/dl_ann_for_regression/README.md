# HomePrice AI — Boston Housing Price Prediction Web Application

A production-oriented Flask and TensorFlow/Keras web application that predicts median owner-occupied home values (**MEDV**, in thousands of USD) across the 13 standard Boston Housing dataset features using your pre-trained Keras `.h5` regression model and fitted `StandardScaler` preprocessing pipeline.

---

## 1. Project Overview

**HomePrice AI** pairs a modular Flask REST API backend with a dark-navy SaaS analytics dashboard built with Bootstrap 5, Vanilla JavaScript, and Chart.js.

Key capabilities:
- **Pre-trained Model & Exact Scaler Reuse:** Loads `boston_housing_price_intelligence.h5` and `scaler.pkl` **once** at application startup and reuses them across all prediction requests without retraining or re-fitting.
- **Dual Input Modes:** Supports **Manual Input** for all 13 features and **Sample Input** with 4 predefined illustrative property profiles (`Low-value`, `Medium-value`, `High-value`, and `Custom`).
- **Strict Validation:** Client-side and server-side validation enforce the exact 13-feature count, order, finite numeric types (rejecting `NaN`, `Infinity`, booleans, strings, missing fields, and extra fields), and domain constraints.
- **Session Prediction History:** Tracks predictions in browser `sessionStorage` with a **View Details** modal and three independent clear actions (**Reset Form**, **Clear Prediction**, and confirmation-gated **Clear History**).
- **Production Readiness:** Application factory pattern, structured request logging, payload size limits, sanitized error responses, automated `pytest` suite, and `wsgi.py` entry point for Gunicorn / Waitress.

---

## 2. Application Architecture

1. **Startup & Artifact Loading (`app/models/model_loader.py`):**
   - `create_app()` loads `boston_housing_price_intelligence.h5` (`compile=False` for cross-version Keras inference compatibility) and `scaler.pkl` (via `joblib.load`) once at boot.
   - Model architecture verified: 4-layer Sequential ANN (`13 -> 64 -> 32 -> 16 -> 1`, 3,521 parameters) with `(None, 13)` input shape.
   - Preprocessing verified: `sklearn.preprocessing.StandardScaler` fitted on 13 features in standard Boston Housing order (`CRIM` through `LSTAT`).
2. **Validation & Prediction Pipeline (`app/utils/validators.py`, `app/services/prediction_service.py`):**
   - Validates JSON structure, exact 13 keys, finite numbers, and feature domain bounds.
   - Builds a `(1, 13)` `float32` array in exact training order, applies `scaler.transform()`, and runs `model.predict(..., verbose=0)`.
   - Converts `MEDV` (thousands of USD) into formatted USD (`predicted_value_usd = round(round(medv, 2) * 1000)`).
3. **Web & REST Layers (`app/routes/`):**
   - `GET /`: Renders the responsive dashboard UI.
   - `GET /api/health`: Reports application and model readiness (`200` healthy / `503` degraded).
   - `POST /api/predict`: Validates JSON input and returns prediction JSON.

---

## 3. Folder Structure

```text
dl_ann_for_regression/
├── app/
│   ├── __init__.py                         # Flask application factory, logging & error handlers
│   ├── models/
│   │   ├── __init__.py
│   │   └── model_loader.py                 # Startup-only Keras .h5 & joblib scaler loader
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── main_routes.py                  # GET / dashboard route
│   │   └── prediction_routes.py            # GET /api/health and POST /api/predict
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── prediction_schema.py            # Standardized JSON success/error envelopes
│   ├── services/
│   │   ├── __init__.py
│   │   └── prediction_service.py           # Preprocessing transform + Keras inference
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── constants.py                    # 13 feature specs & illustrative sample profiles
│   │   └── validators.py                   # Strict 13-feature validation logic
│   ├── templates/
│   │   ├── base.html                       # Sidebar, top navbar, footer layout
│   │   ├── index.html                      # Dashboard KPIs, workspace, About Model
│   │   └── components/
│   │       ├── prediction_form.html        # Manual/Sample mode 13-feature form
│   │       ├── prediction_result.html      # Price card & Chart.js feature visualization
│   │       └── prediction_history.html     # Session table, View Details & Clear modals
│   └── static/
│       ├── css/
│       │   └── style.css                   # Dark-navy glassmorphism SaaS theme
│       └── js/
│           └── app.js                      # Validation, API calls, Chart.js & sessionStorage
├── tests/
│   ├── __init__.py
│   ├── test_prediction_service.py          # Model/scaler loading & inference tests
│   ├── test_routes.py                      # HTTP route, error handling & UI tests
│   └── test_validators.py                  # 13-feature validation & edge-case tests
├── boston_housing_price_intelligence.h5    # Provided pre-trained Keras H5 model
├── scaler.pkl                              # Provided fitted StandardScaler (joblib)
├── config.py                               # Environment-based Flask configuration
├── run.py                                  # Local development entry point
├── wsgi.py                                 # Production WSGI entry point
├── requirements.txt                        # Python dependencies
├── .env.example                            # Environment variable template
├── .gitignore
├── prompt.md
└── README.md
```

---

## 4. Python Environment Setup

Python **3.10+** is recommended. Create and activate a virtual environment:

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

---

## 5. Dependency Installation

Install all required dependencies:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Configure environment variables (optional for local development):
```bash
cp .env.example .env
```

---

## 6. Model and Scaler Placement

The application automatically locates your provided artifacts in the project root:
- `boston_housing_price_intelligence.h5`
- `scaler.pkl`

It also supports placing them in `ml/model/` and `ml/preprocessing/`, or overriding paths via `.env`:
```env
MODEL_PATH=boston_housing_price_intelligence.h5
SCALER_PATH=scaler.pkl
```

---

## 7. How to Run Locally

**Development server (`run.py`):**
```bash
python run.py
```

Or with Waitress on Windows:
```powershell
waitress-serve --host=127.0.0.1 --port=5000 wsgi:app
```

---

## 8. How to Access the Web Application

Once running, open your browser to:
- Dashboard UI: `http://127.0.0.1:5000/`
- Health Check API: `http://127.0.0.1:5000/api/health`

---

## 9. API Endpoint Documentation

### `GET /api/health`
Returns application and ML artifact readiness.

**Success (`200 OK`):**
```json
{
  "success": true,
  "status": "healthy",
  "model_loaded": true,
  "expected_features": 13,
  "model_artifact": "boston_housing_price_intelligence.h5",
  "scaler_artifact": "scaler.pkl",
  "architecture": {
    "model_name": "sequential_1",
    "layers": 4,
    "total_params": 3521,
    "scaler_type": "StandardScaler",
    "input_shape": [null, 13],
    "output_shape": [null, 1]
  },
  "message": "Model and preprocessing pipeline are ready."
}
```

### `POST /api/predict`
Accepts a JSON object containing all 13 Boston Housing features (`CRIM`, `ZN`, `INDUS`, `CHAS`, `NOX`, `RM`, `AGE`, `DIS`, `RAD`, `TAX`, `PTRATIO`, `B`, `LSTAT`).

**Request Example:**
```json
{
  "CRIM": 0.211,
  "ZN": 0.0,
  "INDUS": 7.38,
  "CHAS": 0,
  "NOX": 0.493,
  "RM": 6.229,
  "AGE": 45.1,
  "DIS": 4.49,
  "RAD": 5,
  "TAX": 287.0,
  "PTRATIO": 19.6,
  "B": 395.58,
  "LSTAT": 12.87
}
```

**Success Response (`200 OK`):**
```json
{
  "success": true,
  "prediction": 21.85,
  "predicted_value_usd": 21850,
  "unit": "USD",
  "message": "Prediction generated successfully"
}
```

**Error Response (`400 Bad Request` / `503 Service Unavailable` / `500 Internal Server Error`):**
```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Missing required feature(s): CRIM. All 13 features are required."
  }
}
```

> **MEDV Convention:** `prediction` is expressed in thousands of USD (the original Boston Housing `MEDV` unit). A prediction of `24.50` equals `$24,500`.

---

## 10. How to Run Tests

Run the full automated test suite with `pytest`:
```bash
pytest -v
```

---

## 11. How to Deploy Using Gunicorn (Linux / Cloud PaaS)

1. Set production environment variables (`FLASK_ENV=production`, `SECRET_KEY=<strong-random-key>`, `FLASK_DEBUG=0`).
2. Start the application using the `wsgi:app` entry point:

```bash
gunicorn --bind 0.0.0.0:8000 --workers 2 --threads 4 --timeout 120 wsgi:app
```

**Notes for Linux / Platform Deployment (Render, Railway, AWS EC2, Docker, etc.):**
- Use `--workers 1` or `--workers 2` depending on available RAM, because each Gunicorn worker loads its own TensorFlow runtime and Keras model once at startup.
- Place Nginx or a platform load balancer in front of Gunicorn for TLS termination and reverse proxying.
- Ensure `FLASK_DEBUG` is never enabled in production.

---

## 12. Common Troubleshooting Steps

- **`ValueError: Could not deserialize 'keras.metrics.mse'`**:
  The loader passes `compile=False` to `tf.keras.models.load_model()`, which safely loads the model architecture and weights for inference across Keras 2/3 versions.
- **`pickle.UnpicklingError: invalid load key`**:
  `scaler.pkl` is serialized with `joblib`. The application automatically uses `joblib.load()` first.
- **503 `MODEL_UNAVAILABLE` on `/api/predict`**:
  Verify `MODEL_PATH` and `SCALER_PATH` point to readable files and check `GET /api/health` plus application startup logs.
- **400 `VALIDATION_ERROR` on `/api/predict`**:
  Ensure all 13 feature keys are present with finite numeric values (no strings, `null`, `NaN`, `Infinity`, or extra keys), and `CHAS` is `0` or `1`.
