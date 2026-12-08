"""Main web UI routes."""

from flask import Blueprint, current_app, render_template

from app.utils.constants import FEATURE_SPECS, SAMPLE_PROFILES

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def index():
    """Render the HomePrice AI Boston Housing prediction dashboard."""
    prediction_service = current_app.extensions["prediction_service"]
    model_status = prediction_service.get_status()
    return render_template(
        "index.html",
        app_name=current_app.config.get("APP_NAME", "HomePrice AI"),
        features=FEATURE_SPECS,
        samples=SAMPLE_PROFILES,
        model_status=model_status,
    )
