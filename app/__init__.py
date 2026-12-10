from flask import Flask
from dotenv import load_dotenv

from .config import Settings
from .routes import register_routes


def create_app():
    load_dotenv()
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    settings = Settings.from_env()
    app.config.from_mapping(settings.as_flask_config())
    register_routes(app, settings)
    return app
