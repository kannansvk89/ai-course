"""Main web UI routes."""

from flask import Blueprint, current_app, render_template

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def index():
    """Render the CIFAR-10 image classification web application."""
    model_service = current_app.extensions["model_service"]
    max_mb = round(current_app.config["MAX_CONTENT_LENGTH"] / (1024 * 1024), 1)
    return render_template(
        "index.html",
        model_ready=model_service.is_ready,
        model_name=model_service.model_name,
        classes=current_app.config["CLASS_NAMES"],
        max_upload_mb=max_mb,
    )
