# Learning Documentation

A web chatting application written in Flask that works in real time using Flask-SocketIO. The first iteration was heavily assisted with AI, so I am studying v1-minimal to create v2 without the use of LLMs.

## Stack
- HTML
- CSS
- JavaScript
- Flask (Bcrypt, Login, SocketIO, SQLAlchemy, WTForms)
- SQLite3

## Imports

```python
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
```
- `OS`: Used to import SECRET_KEY from the .env file.
- `DateTime`: Used to get accurate date and time readings to pair with the chat function as a timestamp.
- `Flask`: A lightweight python web framework to host backend of the system.
- `DotEnv`: Assists with loading data from the .env file.
- `Flask-Bcrypt`: Assists with hashing and salting user the password.
- `Flask-Login`
- `Flask-SQLAlchemy`: Integrates SQLAlchemy allowing for simple DB mamagement.
- `Flask-WTForms`: Creates, reads, and validates web forms.

## Initialisation

```python
# Loads the SECRET_KEY from .env
load_dotenv()

# Works out where the file is and forms it into a directory path
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Get SECRET_KEY
# Raise an error if SECRET_KEY not found
SECRET_KEY = os.environ.get("SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError(
        "SECRET_KEY is not set."
    )

# Initialise the Flask app,
# Setup the configurations correctly
app = Flask(__name__)
app.config.update(vs
    SECRET_KEY=SECRET_KEY,
    SQLALCHEMY_DATABASE_URI=f"sqlite:///{os.path.join(BASE_DIR, 'chat.db')}",
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("SESSION_COOKIE_SECURE", "0") == "1",
)

# Initialise all other imports needed
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
csrf = CSRFProtect(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
# Strong session protection protects against session hijacking attempts
login_manager.session_protection = "strong"
socketio = SocketIO(app)

# Initialise constant variables
MAX_USERNAME_LENGTH = 20
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128
MAX_MESSAGE_LENGTH = 2000
```
