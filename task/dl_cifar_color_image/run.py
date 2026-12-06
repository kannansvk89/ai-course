"""Application runner for local development and Windows production serving."""

import os

from app import create_app

env_name = os.environ.get("FLASK_ENV", "development")
app = create_app(env_name)


if __name__ == "__main__":
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "5000"))

    if env_name == "production":
        try:
            from waitress import serve

            serve(app, host=host, port=port, threads=int(os.environ.get("THREADS", "4")))
        except ImportError:
            raise SystemExit(
                "Production mode requires Gunicorn (Linux/Docker) or Waitress (Windows)."
            )
    else:
        app.run(host=host, port=port, debug=app.config.get("DEBUG", False))
