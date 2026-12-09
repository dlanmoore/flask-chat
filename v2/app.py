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
MIN_USERNAME_LENGTH = 2
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 32
MAX_MESSAGE_LENGTH = 2000

"""
USER DATABASE SCHEMA
db.Model = Database Model for SQLAlchemy
UserMixin = Provides Flask-Login functionality for the User
id = Creates an automatically incrementing primary key (int)
username = MAX_USERNAME_LENGTH, no duplicates, cannot be NULL
password = Stores the users password hash, cannot be NULL
messages = Creates a relationship to the message model
           "Message" Connects to the message model
           "backref=user" Allows access to the associated user using message.user
           "lazy=True" Loads messages only when requested
           "cascade=all,del-orphan" Deletes a users messages their account is deleted
           
"""
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(MAX_USERNAME_LENGTH), unique=True, nullable=False)
    password = db.Column(db.String(MAX_PASSWORD_LENGTH), nullable=False)
    messages = db.relationship(
        "Message",
        backref="user",
        lazy=True,
        cascade="all, delete-orphan",
    )

"""
MESSAGE DATABASE SCHEMA
db.Model = Database Model for SQLAlchemy
id = Creates an automatically incrementing primary key (int)
user_id = Stores the users ID using a foreign key that belongs to the `user` table, cannot be NULL
content = Must not exceed MAX_MESSAGE_LENGTH and it cannot be NULL
timestamp = "db.DateTime" Designed to store date and time values
            "nullable=False" Cannot be NULL
            "default=lambda..." Runs a function to retrieve the current date and time
"""
class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    content = db.Column(db.String(MAX_MESSAGE_LENGTH), nullable=False)
    timestamp = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )