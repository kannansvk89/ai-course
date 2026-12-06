"""Production WSGI entry point for Gunicorn and Waitress."""

import os

from app import create_app

application = create_app(os.environ.get("FLASK_ENV", "production"))
app = application
