import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask

from .extensions import db, bcrypt, login_manager

# Project root (the folder that contains app.py, templates and instance).
BASE_DIR = Path(__file__).resolve().parent.parent


def create_app():
    """Create and configure the Flask application."""
    load_dotenv()  # Loads variables from inside .env

    app = Flask(
        __name__,
        template_folder=str(BASE_DIR / 'templates'),
        instance_path=str(BASE_DIR / 'instance'),
    )
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'  # Connect app to database.db
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')  # Load the secret key into config

    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    # Imported inside the factory so the blueprints can import the extensions
    # and models above without creating a circular import.
    from .auth import auth
    from .main import main
    app.register_blueprint(auth)
    app.register_blueprint(main)

    return app
