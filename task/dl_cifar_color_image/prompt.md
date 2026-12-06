Act as a Senior Python Developer, Machine Learning Engineer, Flask Backend Architect, UI/UX Designer, and DevOps Engineer.

I want you to build a complete, production-quality MNIST handwritten digit recognition web application using my existing trained MNIST model.

The application must allow users to upload an image containing a handwritten digit (0-9), predict the digit using my pre-trained model, display prediction confidence, maintain prediction history, and provide an option to clear previous predictions.

IMPORTANT:
- First inspect my existing project workspace and locate the uploaded/trained MNIST model file.
- Do not train a new model. Reuse my existing trained model.
- Identify the model format (Keras .h5, .keras, SavedModel, or another supported format).
- Understand the model input shape, output shape, preprocessing requirements, and architecture before implementing the prediction pipeline.
- If the model file is missing, ask me to provide it rather than creating a dummy model.
- Do not replace my trained model with a randomly initialized model.

==================================================
1. PROJECT OBJECTIVE
==================================================

Build a modern, premium-looking MNIST Digit Recognition web application.

Technology stack:

Backend:
- Python 3.10+
- Flask
- TensorFlow / Keras
- NumPy
- Pillow
- OpenCV (only if required)
- Gunicorn for production deployment

Frontend:
- HTML5
- CSS3
- Bootstrap 5 or modern custom CSS
- JavaScript
- Chart.js (if useful for confidence visualization)

The application should be responsive and work on desktop, tablet, and mobile devices.

==================================================
2. CORE FUNCTIONAL REQUIREMENTS
==================================================

A. IMAGE UPLOAD

Create an attractive image-upload component.

Requirements:
- Support PNG, JPG, JPEG, and WEBP.
- Allow drag-and-drop image uploads.
- Allow users to browse and select an image.
- Show an image preview before prediction.
- Provide a clear indication of supported image formats.
- Validate file size and file type.
- Display meaningful validation errors.
- Prevent invalid or corrupted image uploads.

B. DIGIT PREDICTION

When the user uploads an image and clicks the Predict button:

1. Send the image to the Flask backend.
2. Read the uploaded image.
3. Convert it to grayscale.
4. Resize it to 28x28 pixels.
5. Apply preprocessing consistent with the existing trained model.
6. Normalize pixel values appropriately (for example, divide by 255 if the model expects values between 0 and 1).
7. Reshape the image to match the model's expected input dimensions.
8. Pass the processed image to the trained model.
9. Obtain prediction probabilities using the model.
10. Identify the digit with the highest probability.

IMPORTANT PREPROCESSING CONSIDERATIONS:

MNIST images generally contain:
- Black background.
- White handwritten digits.
- 28x28 pixel dimensions.
- Normalized pixel values.

Uploaded images may have:
- White backgrounds with black digits.
- Different image dimensions.
- Different brightness and contrast.
- Extra whitespace around the handwritten digit.

Implement appropriate image preprocessing, including:
- Grayscale conversion.
- Background detection and inversion when necessary.
- Digit cropping and centering when appropriate.
- Aspect ratio preservation.
- Resizing and padding to 28x28.
- Pixel normalization.

Do not blindly invert every image. Ensure preprocessing is compatible with the actual model's training pipeline.

C. PREDICTION RESULT UI

After prediction, display:

- Predicted digit prominently (0-9).
- Prediction confidence percentage.
- Uploaded image preview.
- Top 3 most probable digit predictions.
- Confidence distribution for all 10 digits.

Create a beautiful result card with a smooth animation.

For example:

Predicted Digit: 7
Confidence: 98.75%

Top Predictions:
7 - 98.75%
1 - 0.85%
9 - 0.25%

Display a horizontal confidence bar chart or a clean visual chart showing the probabilities of digits 0-9.

D. PREDICTION HISTORY

Maintain a prediction history during the current browser session.

Each history item should contain:
- Uploaded image thumbnail.
- Predicted digit.
- Confidence percentage.
- Prediction timestamp.

Requirements:
- Display the most recent predictions first.
- Allow users to perform multiple predictions.
- Do not overwrite previous predictions.
- Add a Clear History button.
- Ask for confirmation before clearing all history.
- Once confirmed, clear the prediction history and reset the result section.
- Ensure the UI updates immediately without requiring a page reload.

History can be maintained in browser session state or localStorage. Do not store uploaded images permanently on the server.

E. RESET / CLEAR FUNCTIONALITY

Provide two separate actions:

1. Clear Current:
   - Clear the selected image.
   - Reset the prediction result.
   - Reset the preview.
   - Allow another image to be uploaded.

2. Clear History:
   - Remove all previous predictions.
   - Ask for confirmation.
   - Update the history section immediately.

==================================================
3. UI/UX DESIGN REQUIREMENTS
==================================================

I want a premium SaaS-style user interface.

Design inspiration:
- Modern AI SaaS dashboards.
- Stripe dashboard.
- Linear.
- Vercel.
- Modern analytics platforms.

Color palette:
- Primary background: #0B1020
- Secondary background: #131B2E
- Card background: #182338
- Primary accent: #7C5CFC
- Secondary accent: #20C9A6
- Highlight: #38BDF8
- Primary text: #F8FAFC
- Secondary text: #94A3B8

Design requirements:

1. Premium dark theme.
2. Clean typography.
3. Modern rounded cards.
4. Subtle gradients.
5. Soft shadows and borders.
6. Smooth hover animations.
7. Attractive upload area with drag-and-drop interaction.
8. Beautiful prediction result visualization.
9. Consistent spacing and alignment.
10. Responsive layout.

Suggested application layout:

HEADER:
- Application logo/icon.
- Application name: DigitAI.
- Subtitle: Intelligent Handwritten Digit Recognition.
- Small status indicator: Model Ready.

MAIN SECTION:

Left panel:
- Image upload area.
- Drag-and-drop support.
- Image preview.
- Predict button.
- Clear Current button.

Right panel:
- Prediction result.
- Large predicted digit.
- Confidence percentage.
- Top 3 predictions.
- Probability distribution chart.

BOTTOM SECTION:
- Recent Prediction History.
- History cards with thumbnails.
- Clear History button.
- Empty state when no predictions exist.

Add:
- Loading spinner while predicting.
- Button loading states.
- Success and error notifications.
- Smooth transitions.
- Attractive empty states.
- Mobile-friendly navigation and layout.

Avoid making the UI look like a basic college project. It should look like a polished commercial AI product.

==================================================
4. PRODUCTION-GRADE PROJECT STRUCTURE
==================================================

Create a clean, modular, maintainable folder structure.

Use the following structure as a starting point:

mnist-digit-recognition/
│
├── app/
│   ├── __init__.py
│   ├── config.py
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── main_routes.py
│   │   └── prediction_routes.py
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── model_service.py
│   │   └── prediction_service.py
│   │
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── image_preprocessor.py
│   │   └── validators.py
│   │
│   ├── templates/
│   │   ├── base.html
│   │   ├── index.html
│   │   └── components/
│   │
│   └── static/
│       ├── css/
│       │   └── style.css
│       ├── js/
│       │   ├── app.js
│       │   ├── upload.js
│       │   └── prediction.js
│       └── images/
│
├── models/
│   └── mnist_model.keras
│
├── tests/
│   ├── __init__.py
│   ├── test_routes.py
│   ├── test_prediction.py
│   └── test_preprocessing.py
│
├── logs/
│
├── .env.example
├── .gitignore
├── config.py
├── requirements.txt
├── run.py
├── wsgi.py
├── Dockerfile
├── docker-compose.yml
├── README.md
└── gunicorn.conf.py

You may adjust this structure based on the existing model format and implementation requirements.

Keep the application modular. Do not put the entire application logic inside app.py.

==================================================
5. BACKEND IMPLEMENTATION
==================================================

Implement the following:

A. MODEL SERVICE

Create model_service.py.

Responsibilities:
- Load the existing trained model only once during application startup.
- Avoid reloading the model for every prediction.
- Handle model-loading errors gracefully.
- Expose a reusable prediction method.
- Keep model-loading logic separate from Flask routes.

B. IMAGE PREPROCESSOR

Create image_preprocessor.py.

Responsibilities:
- Accept uploaded image bytes.
- Validate the image.
- Convert to grayscale.
- Detect and normalize background polarity.
- Crop and center the digit where appropriate.
- Resize and pad to the expected dimensions.
- Normalize pixel values.
- Reshape the NumPy array according to the model input shape.

Ensure the preprocessing pipeline is tested and consistent with the trained model.

C. PREDICTION SERVICE

Create prediction_service.py.

Responsibilities:
- Receive the processed image.
- Invoke the trained model.
- Extract probabilities.
- Calculate the predicted digit.
- Calculate confidence percentage.
- Return top 3 predictions.
- Return all 10 digit probabilities.

D. FLASK API

Create REST API endpoints.

GET /
- Render the main web application.

GET /health
- Return application health status.
- Return model readiness status.

POST /api/predict
- Accept multipart/form-data image upload.
- Validate uploaded image.
- Process the image.
- Generate prediction.
- Return structured JSON response.

Example response:

{
  "success": true,
  "predicted_digit": 7,
  "confidence": 98.75,
  "top_predictions": [
    {"digit": 7, "confidence": 98.75},
    {"digit": 1, "confidence": 0.85},
    {"digit": 9, "confidence": 0.25}
  ],
  "probabilities": {
    "0": 0.001,
    "1": 0.0085,
    "2": 0.001,
    "3": 0.002,
    "4": 0.001,
    "5": 0.001,
    "6": 0.001,
    "7": 0.9875,
    "8": 0.001,
    "9": 0.002
  }
}

The values above are illustrative. Return actual model predictions.

Use proper HTTP status codes and structured error responses.

==================================================
6. SECURITY AND ERROR HANDLING
==================================================

Implement production-level basic security.

- Validate file extensions and actual image content.
- Limit maximum upload size (e.g. 5 MB).
- Use secure filename handling where applicable.
- Do not trust user-provided filenames.
- Do not permanently save uploaded files unless required.
- Prevent path traversal.
- Handle corrupted images.
- Handle missing model files.
- Handle model inference errors.
- Avoid exposing internal stack traces to users.
- Keep sensitive configuration in environment variables.
- Configure appropriate logging.
- Disable Flask debug mode in production.
- Use safe error messages.

==================================================
7. TESTING
==================================================

Create automated tests using pytest.

Test cases:

1. Application starts successfully.
2. Model loads successfully.
3. Health endpoint works.
4. Valid PNG image prediction works.
5. Valid JPG image prediction works.
6. Invalid file upload is rejected.
7. Unsupported file type is rejected.
8. Oversized image is rejected.
9. Corrupted image is handled properly.
10. Prediction response contains all required fields.
11. Preprocessing returns the expected tensor shape.
12. Model inference returns valid probabilities.

Mock the model where appropriate to keep unit tests fast.

==================================================
8. DEPLOYMENT
==================================================

Prepare the application for production deployment.

Requirements:
- Create requirements.txt with compatible dependency versions.
- Create a production WSGI entry point.
- Configure Gunicorn.
- Create a Dockerfile.
- Create docker-compose.yml if useful.
- Include environment configuration.
- Provide deployment instructions.

The application should be deployable on:
- Render
- Railway
- AWS EC2
- Any standard Linux server.

Make sure the model file is included in the deployment artifact or mounted from a configured model path.

Do not use Flask's development server in production.

==================================================
9. README DOCUMENTATION
==================================================

Create a detailed README.md containing:

- Project overview.
- Application features.
- Technology stack.
- Project folder structure.
- Prerequisites.
- Python virtual environment setup.
- Dependency installation.
- Model file configuration.
- How to run locally.
- How to execute tests.
- How to deploy using Gunicorn.
- How to deploy using Docker.
- API documentation.
- Common errors and troubleshooting.

==================================================
10. DEVELOPMENT EXECUTION PLAN
==================================================

Follow this implementation sequence:

PHASE 1:
Inspect the workspace and locate the trained MNIST model. Identify its architecture, expected input shape, output shape, and preprocessing requirements.

PHASE 2:
Create the production-grade project folder structure.

PHASE 3:
Implement Flask application initialization, configuration, routes, and services.

PHASE 4:
Implement image preprocessing and model inference.

PHASE 5:
Implement the premium frontend with responsive HTML, CSS, and JavaScript.

PHASE 6:
Integrate image upload, prediction, confidence visualization, and history management.

PHASE 7:
Implement error handling, security, and logging.

PHASE 8:
Write automated tests and execute them.

PHASE 9:
Configure Gunicorn and Docker deployment.

PHASE 10:
Update README.md and verify the complete application.

==================================================
11. IMPORTANT DEVELOPMENT RULES
==================================================

- Do not just provide sample code. Create the actual project files in my workspace.
- Implement complete working functionality.
- Do not leave TODO comments or placeholder methods.
- Do not use dummy prediction results.
- Do not train another MNIST model.
- Reuse my existing trained model.
- Keep the backend modular and maintainable.
- Follow Python best practices and PEP 8.
- Use meaningful class names, function names, and variable names.
- Add useful logging.
- Make the UI visually impressive.
- Ensure frontend and backend integration works.
- Test the complete application before declaring it complete.

Before finishing:
1. Run the application.
2. Test image upload.
3. Test actual model predictions.
4. Test clear current functionality.
5. Test clear history functionality.
6. Test error scenarios.
7. Fix any discovered issues.

Finally, provide:
- Completed project folder structure.
- Summary of implemented features.
- Instructions to run locally.
- Instructions to deploy.
- Test execution results.
- Any assumptions made about model preprocessing.

Start by inspecting my existing workspace and trained MNIST model, then implement the application step by step.