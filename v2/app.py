import os
from dotenv import load_dotenv
from flask import Flask

# Load the environment variables from .env
# Retrieve the SECRET_KEY
# Raise an error if SECRET_KEY not found
load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY not set")

# Retrieve the full path from where the file is
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Create a new Flask application and set the Flask configurations
# SQLALCHEMY_DATABASE_URI: where SQLAlchemy stores and accesses the DB
# SQLALCHEMY_TRACK_MODIFICATIONS: do not store any modifications in memory
# SESSION_COOKIE_HTTPONLY: prevent JS from accessing session cookie (protects against attacks)
# SESSION_COOKIE_SAMESITE: restricts when browsers can send the session cookie (protects against attacks)
# SESSION_COOKIE_SECURE: Session cookie can only be sent over HTTPS not HTTP
app = Flask(__name__)
app.config.update(
    SECRET_KEY=SECRET_KEY,
    SQLALCHEMY_DATABASE_URI=f"sqlite:///{os.path.join(BASE_DIR, 'chat.db')}",
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=1
)