import os
from datetime import datetime, timezone
from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, url_for
from flask_bcrypt import Bcrypt
from flask_login import (
    LoginManager,
    UserMixin,
    current_user,
    login_required,
    login_user,
    logout_user,
)
from flask_socketio import SocketIO, emit
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect, FlaskForm
from sqlalchemy.exc import IntegrityError
from wtforms import PasswordField, StringField, SubmitField
from wtforms.validators import InputRequired, Length, Regexp, ValidationError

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

# Initialise all extensions and services Flask needs to use
db = SQLAlchemy(app)                         # Database management
bcrypt = Bcrypt(app)                         # Password hashing
csrf = CSRFProtect(app)                      # CSRF Protection (protects against unauthorised requests)
login_manager = LoginManager(app)            # User authentication
login_manager.login_view = "login"           # Redirect unauthenticated users to the login func
login_manager.session_protection = "strong"  # Detects and protects against suspicious session changes
socketio = SocketIO(app)                     # Real-time communication

# Define constant variables
MAX_USERNAME_LENGTH = 20
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128
MAX_MESSAGE_LENGTH = 2000