from flask import Flask
from flask_cors import CORS
from app.core.config import Config
from app.api.routes import api


def create_app() -> Flask:
    """Application factory for the Flask app."""
    app = Flask(__name__)
    app.config.from_object(Config)

    # Enable CORS for all routes
    CORS(app)

    # Register blueprints
    app.register_blueprint(api, url_prefix="/api")

    return app


# Create app instance for gunicorn
Config.validate()
app = create_app()

if __name__ == "__main__":
    app.run(debug=Config.DEBUG, host="0.0.0.0", port=5000)
