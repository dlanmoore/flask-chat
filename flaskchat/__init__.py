import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask
from sqlalchemy import inspect, text

from .extensions import db, bcrypt, login_manager, socketio

# Project root (the folder that contains app.py, templates and instance).
BASE_DIR = Path(__file__).resolve().parent.parent


def _ensure_message_room_column():
    """Add the room column to databases created before rooms existed."""
    inspector = inspect(db.engine)

    if 'message' not in inspector.get_table_names():
        return

    columns = {column['name'] for column in inspector.get_columns('message')}
    if 'room' in columns:
        return

    # Existing messages belong to the first room.
    with db.engine.begin() as connection:
        connection.execute(
            text('ALTER TABLE message ADD COLUMN room INTEGER NOT NULL DEFAULT 1')
        )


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
    socketio.init_app(app)

    # Imported inside the factory so the blueprints and socket handlers can
    # import the extensions and models above without creating circular imports.
    from .auth import auth
    from .main import main
    from . import events  # noqa: F401  (registers the SocketIO handlers)
    app.register_blueprint(auth)
    app.register_blueprint(main)

    with app.app_context():
        db.create_all()
        _ensure_message_room_column()

    return app
