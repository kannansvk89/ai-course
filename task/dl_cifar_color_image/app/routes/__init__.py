"""Route blueprints package."""

from app.routes.main_routes import main_bp
from app.routes.prediction_routes import prediction_bp

__all__ = ["main_bp", "prediction_bp"]
