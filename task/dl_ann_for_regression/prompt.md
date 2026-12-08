Act as a Senior Full-Stack Python Developer, Machine Learning Engineer, UI/UX Designer, and DevOps Engineer.

Build a complete, production-grade Boston Housing Price Prediction Web Application using Flask, TensorFlow/Keras, HTML5, CSS3, JavaScript, and Bootstrap 5.

PROJECT OBJECTIVE:
Build a beautiful, responsive web application where users can enter all 13 Boston Housing dataset features manually or select predefined sample inputs and predict the median house value using my existing trained Keras H5 model.

IMPORTANT MODEL REQUIREMENTS:
1. I will provide an existing trained Keras .h5 model file.
2. Locate the model file in the project and load it using tensorflow.keras.models.load_model().
3. Do not train a new model or replace my existing model.
4. Load the model only once when the Flask application starts.
5. Reuse the loaded model for all prediction requests.
6. Identify whether the model expects normalized or standardized inputs.
7. If a scaler was used during training, use the exact same fitted scaler. If I provide a scaler file, load and reuse it.
8. Never fit a new scaler on user input or prediction-time data.
9. Validate the input feature count, order, data types, and acceptable values.
10. The model output is MEDV, the predicted median value of an owner-occupied home, conventionally expressed in thousands of USD in the original dataset. Display the output with the correct unit and explain this convention.
11. If preprocessing information is missing, inspect the available project files and clearly document what must be confirmed instead of guessing.
12. Handle model loading and prediction errors gracefully.

BOSTON HOUSING INPUT FEATURES:
Create an attractive form containing exactly these 13 features in this order:

1. CRIM - Per capita crime rate by town.
2. ZN - Proportion of residential land zoned for lots over 25,000 sq.ft.
3. INDUS - Proportion of non-retail business acres per town.
4. CHAS - Charles River dummy variable (1 if tract bounds river, 0 otherwise).
5. NOX - Nitric oxides concentration.
6. RM - Average number of rooms per dwelling.
7. AGE - Proportion of owner-occupied units built before 1940.
8. DIS - Weighted distances to five Boston employment centres.
9. RAD - Index of accessibility to radial highways.
10. TAX - Full-value property-tax rate per $10,000.
11. PTRATIO - Pupil-teacher ratio by town.
12. B - 1000(Bk - 0.63)^2, where Bk is the proportion of Black residents by town in the historical dataset.
13. LSTAT - Percentage of lower-status population.

INPUT FORM REQUIREMENTS:
- Provide a clean, professional form with all 13 fields.
- Use floating-point or appropriate numeric inputs.
- Add clear labels, descriptions, and tooltips for every feature.
- Show reasonable dataset-informed example values or ranges, but do not treat them as universal real-estate constraints.
- Mark all fields as mandatory.
- Add client-side and server-side validation.
- Show inline validation messages.
- Provide a Reset Form button.
- Provide a Predict House Price button.

USER INPUT OPTIONS:
Provide two modes:

MODE 1: MANUAL INPUT
Users can manually enter all 13 feature values.

MODE 2: SAMPLE INPUT
Provide a dropdown with predefined sample profiles such as:
- Low-value property profile
- Medium-value property profile
- High-value property profile
- Custom sample profile

When a sample is selected, automatically populate all 13 input fields with its corresponding values. Clearly indicate that these are illustrative sample inputs and not guaranteed market valuations.

PREDICTION FUNCTIONALITY:
- When the user clicks Predict House Price, submit the 13 input features to Flask using POST /api/predict.
- Use JSON for the API request and response.
- Pass the features to the loaded Keras model in the exact training order.
- Apply the same preprocessing used during model training.
- Return the predicted MEDV value.
- Display the prediction with a visually appealing result card.
- Format the result to two decimal places.
- Display the estimated value in USD using the dataset's original convention (MEDV in thousands of USD).
- Example: if the prediction is 24.50, display $24,500.
- Include a short explanation that this is a model estimate based on historical data, not a current real-estate appraisal.

PREDICTION RESULT UI:
Create an attractive prediction result section with:
- Predicted House Value.
- Large, prominent price typography.
- A currency icon.
- A short prediction summary.
- A compact visualization of the 13 submitted feature values.
- A button to make another prediction.
- A button to clear the current prediction.

PREDICTION HISTORY:
Create a Recent Predictions section.
- Maintain prediction history during the current browser session.
- Display recent predictions in a clean table or card layout.
- Include prediction date and time.
- Include predicted house value.
- Include a View Details action.
- Include a Clear History button.
- Clear History must remove all previous prediction records from the UI and session storage.
- Ask for confirmation before clearing the entire history.
- Do not store sensitive user information.
- Do not use a database unless necessary.

CLEAR FUNCTIONALITY:
Implement three separate clear actions:
1. Clear Form: Clears all 13 input fields.
2. Clear Prediction: Removes the currently displayed result.
3. Clear History: Removes all previous prediction records.
Ensure all three actions work independently.

PREMIUM UI/UX DESIGN:
Create a premium SaaS-style dashboard with a modern real-estate analytics aesthetic.

Design guidelines:
- Primary background: Deep midnight navy (#101827).
- Secondary background: Dark slate (#172338).
- Accent color: Premium teal (#20C7B7).
- Secondary accent: Soft blue (#648CFF).
- Highlight color: Warm gold (#F4BD65).
- Text: White (#F7F9FC).
- Secondary text: Muted slate (#A8B3C7).
- Use subtle gradients, glassmorphism, soft shadows, and rounded corners.
- Use clean typography such as Inter or Manrope.
- Use Lucide icons or Bootstrap Icons.
- Add smooth hover effects and subtle transitions.
- Avoid excessive animations.
- Keep the UI elegant, uncluttered, and professional.

LAYOUT:
1. SIDEBAR:
   - Application logo: HomePrice AI.
   - Dashboard.
   - Price Prediction.
   - Prediction History.
   - About Model.
   - Sidebar should be collapsible on desktop and responsive on mobile.

2. TOP NAVIGATION:
   - Application title.
   - Small model status indicator.
   - Current date.
   - Responsive navigation.

3. DASHBOARD:
   - Welcome heading.
   - Short application description.
   - Three summary cards:
     a. Model Status: Loaded / Error.
     b. Number of Features: 13.
     c. Predictions This Session.
   - Main prediction form.
   - Prediction result panel.
   - Recent prediction history.

4. ABOUT MODEL SECTION:
   - Explain the Boston Housing dataset.
   - Explain regression prediction.
   - Describe the 13 features.
   - Explain the MEDV target variable.
   - Mention that the dataset is historical and not suitable for current property valuation without appropriate retraining and validation.

5. FOOTER:
   - Boston Housing Price Prediction.
   - Powered by Flask and TensorFlow/Keras.
   - Machine Learning Demo.

TECHNICAL ARCHITECTURE:
Backend:
- Python 3.10 or compatible version.
- Flask.
- TensorFlow/Keras.
- NumPy.
- Pandas where needed.
- Scikit-learn only if required by the original preprocessing pipeline.
- Flask-CORS only if separate frontend/backend origins are required.

Frontend:
- HTML5.
- CSS3.
- Bootstrap 5.
- Vanilla JavaScript.
- Bootstrap Icons or Lucide icons.
- Chart.js if a visualization is useful.

PRODUCTION-GRADE FOLDER STRUCTURE:
Create a maintainable structure similar to:

boston-housing-predictor/
│
├── app/
│   ├── __init__.py
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── main_routes.py
│   │   └── prediction_routes.py
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   └── prediction_service.py
│   │
│   ├── models/
│   │   └── model_loader.py
│   │
│   ├── schemas/
│   │   └── prediction_schema.py
│   │
│   ├── utils/
│   │   ├── validators.py
│   │   └── constants.py
│   │
│   ├── templates/
│   │   ├── base.html
│   │   ├── index.html
│   │   └── components/
│   │       ├── prediction_form.html
│   │       ├── prediction_result.html
│   │       └── prediction_history.html
│   │
│   └── static/
│       ├── css/
│       │   └── style.css
│       ├── js/
│       │   └── app.js
│       └── images/
│
├── ml/
│   ├── model/
│   │   └── boston_housing_model.h5
│   └── preprocessing/
│       └── scaler.pkl (only if supplied)
│
├── tests/
│   ├── __init__.py
│   ├── test_routes.py
│   ├── test_prediction_service.py
│   └── test_validators.py
│
├── config.py
├── run.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── wsgi.py

Adjust this structure if the existing project already contains relevant files. Do not overwrite or delete my existing model or preprocessing artifacts.

BACKEND IMPLEMENTATION:
1. Use Flask application factory pattern.
2. Separate routes, services, model loading, and validation.
3. Load the model once during application initialization.
4. Implement GET / for the main dashboard.
5. Implement POST /api/predict for predictions.
6. Implement GET /api/health for application and model health.
7. Return consistent JSON responses.
8. Add structured logging.
9. Implement proper HTTP status codes.
10. Handle invalid inputs, missing fields, non-numeric values, NaN, infinity, and prediction failures.
11. Never expose stack traces or internal filesystem paths to end users.
12. Use environment-based configuration.
13. Ensure the application can run with Flask development server locally and Gunicorn in production.
14. Do not use Flask's debug mode in production.

API RESPONSE FORMAT:
Successful response:
{
  "success": true,
  "prediction": 24.50,
  "predicted_value_usd": 24500,
  "unit": "USD",
  "message": "Prediction generated successfully"
}

Error response:
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Please provide all 13 valid numeric features."
  }
}

SECURITY AND PERFORMANCE:
- Validate all incoming API data.
- Restrict request payload size.
- Do not allow arbitrary model paths from user input.
- Do not expose sensitive server information.
- Avoid reloading the model on each request.
- Keep dependencies compatible with the existing Keras model.
- Add appropriate error handling.
- Use production-safe Flask configuration.
- Add a basic request logging strategy.

TESTING:
Create tests for:
- Successful prediction.
- Missing input features.
- Extra input features.
- Invalid numeric values.
- NaN and infinity.
- Model loading failure.
- Prediction API error responses.
- Health endpoint.
- Form reset and prediction history clear functionality.

DEPLOYMENT:
Prepare the application for deployment using Gunicorn.

Include:
- requirements.txt with compatible dependencies.
- wsgi.py entry point.
- Gunicorn startup command.
- Environment variable configuration.
- Deployment instructions.
- Production configuration.
- Instructions for deploying on a Linux server or a suitable Python hosting platform.

README:
Write a detailed README including:
1. Project overview.
2. Application architecture.
3. Folder structure.
4. Python environment setup.
5. Dependency installation.
6. Model and scaler placement.
7. How to run locally.
8. How to access the web application.
9. API endpoint documentation.
10. How to run tests.
11. How to deploy using Gunicorn.
12. Common troubleshooting steps.

IMPLEMENTATION WORKFLOW:
Follow these steps carefully:
1. Inspect the current Antigravity workspace and identify all existing files.
2. Locate my provided Keras H5 model.
3. Inspect the model architecture, input shape, and output shape.
4. Identify whether a scaler or preprocessing artifact is available.
5. Determine the exact 13-feature input order and preprocessing requirements.
6. Create the production-grade project structure.
7. Implement the Flask backend.
8. Build the premium responsive frontend.
9. Integrate the frontend with the prediction API.
10. Implement sample profiles and clear/reset functionality.
11. Run the application and test the complete prediction flow.
12. Fix all runtime errors.
13. Run automated tests.
14. Verify mobile and desktop responsiveness.
15. Prepare the final README and deployment instructions.

IMPORTANT DEVELOPMENT RULES:
- Do not just generate a static UI or mock prediction.
- Connect the UI to the actual Keras model.
- Do not hardcode prediction results.
- Do not train a new model.
- Do not silently assume that inputs are already normalized.
- Do not invent scaler parameters.
- Keep the application modular and maintainable.
- Write clean, readable, well-commented Python code.
- Use reusable frontend components and functions.
- Ensure every visible button has working functionality.
- Do not stop after creating the folder structure.
- Actually execute and verify the application wherever the environment allows.
- If any required model artifact or preprocessing information is missing, clearly identify it and ask me before making assumptions.

FINAL EXPECTED DELIVERABLE:
A fully functional, visually polished, production-oriented Boston Housing Price Prediction web application powered by my existing Keras H5 model, with 13-feature input, sample data selection, real-time prediction, prediction history, independent clear/reset actions, Flask REST API, automated tests, and Gunicorn deployment readiness.