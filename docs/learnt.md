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

# Class Definitions

```python
class User(db.Model, UserMixin):
    """
    Database model representing a registered user.
    Stores user credentials and provides a relationship to their messages.
    """

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(MAX_USERNAME_LENGTH), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    messages = db.relationship(
        "Message",
        backref="user",
        lazy=True,
        cascade="all, delete-orphan",
    )


class Message(db.Model):
    """
    Database model representing a chat message.
    Stores the message content, its author's ID and the time it was created.
    Each message belongs to one user.
    """

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
```

# User Loader

```python
"""
Logins in the user and creates an authenticated session
"""
@login_manager.user_loader
def load_user(user_id):
    try:
        return db.session.get(User, int(user_id))
    except (TypeError, ValueError):
        return None
```

# Flask Form Classes

```python
"""
REGISTRATION FORM

USERNAME:
- required
- minimum length of 3 characters
- maximum length of MAX_USERNAME_LENGTH
- only allows letters, numbers and underscores
- strips leading and trailing whitespace
- checks database for existing usernames

PASSWORD:
- required
- minimum length of MIN_PASSWORD_LENGTH
- maximum length of MAX_PASSWORD_LENGTH
- rendered as a masked password input

LOGIN FORM

USERNAME:
- required
- maximum length of MAX_USERNAME_LENGTH
- strips leading and trailing whitespace

PASSWORD:
- required
- maximum length of MAX_PASSWORD_LENGTH
- rendered as a masked password input
"""
class RegisterForm(FlaskForm):
    username = StringField(
        "Username",
        validators=[
            InputRequired(),
            Length(min=3, max=MAX_USERNAME_LENGTH),
            Regexp(
                r"^[A-Za-z0-9_]+$",
                message="Use letters, numbers, and underscores only.",
            ),
        ],
        filters=[lambda value: value.strip() if value else value],
        render_kw={
            "placeholder": "Username",
            "autocomplete": "username",
            "maxlength": MAX_USERNAME_LENGTH,
        },
    )
    password = PasswordField(
        "Password",
        validators=[
            InputRequired(),
            Length(min=MIN_PASSWORD_LENGTH, max=MAX_PASSWORD_LENGTH),
        ],
        render_kw={
            "placeholder": "Password",
            "autocomplete": "new-password",
            "maxlength": MAX_PASSWORD_LENGTH,
        },
    )
    submit = SubmitField("Register")

    def validate_username(self, username):
        if User.query.filter_by(username=username.data).first():
            raise ValidationError("Username is already taken.")


class LoginForm(FlaskForm):
    username = StringField(
        "Username",
        validators=[InputRequired(), Length(max=MAX_USERNAME_LENGTH)],
        filters=[lambda value: value.strip() if value else value],
        render_kw={
            "placeholder": "Username",
            "autocomplete": "username",
            "maxlength": MAX_USERNAME_LENGTH,
        },
    )
    password = PasswordField(
        "Password",
        validators=[InputRequired(), Length(max=MAX_PASSWORD_LENGTH)],
        render_kw={
            "placeholder": "Password",
            "autocomplete": "current-password",
            "maxlength": MAX_PASSWORD_LENGTH,
        },
    )
    submit = SubmitField("Login")
```

# App Routes

```python
@app.route("/")
def index():
    """
    INDEX ROUTE (/):
    - Checks whether the user is authenticated.
    - Authenticated => redirects to /chat.
    - Unauthenticated => redirects to /login.
    """
    if current_user.is_authenticated:
        return redirect(url_for("chat"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    """
    REGISTRATION ROUTE (/register):
    - GET: Displays the registration form.
    - POST: Validates submitted registration details.
    - Redirects authenticated users to /chat.
    - Hashes the password using Bcrypt before storing it.
    - Attempts to create a new user in the database.
    - Rolls back the transaction if a database integrity error occurs.
    - Redirects to /login following successful registration.
    """
    if current_user.is_authenticated:
        return redirect(url_for("chat"))

    form = RegisterForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            password=bcrypt.generate_password_hash(form.password.data).decode("utf-8"),
        )
        db.session.add(user)

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("Username is already taken.", "error")
        else:
            flash("Account created. Please log in.", "success")
            return redirect(url_for("login"))

    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    """
    LOGIN ROUTE (/login):
    - GET: Displays the login form.
    - POST: Validates submitted login details.
    - Redirects authenticated users to /chat.
    - Retrieves the user from the database using their username.
    - Checks the submitted password against the stored password hash.
    - Establishes an authenticated session following successful login.
    - Displays an error if the credentials are incorrect.
    """
    if current_user.is_authenticated:
        return redirect(url_for("chat"))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()

        if user and bcrypt.check_password_hash(user.password, form.password.data):
            login_user(user)
            return redirect(url_for("chat"))

        flash("Incorrect username or password", "error")

    return render_template("login.html", form=form)


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    """
    LOGOUT ROUTE (/logout):
    - POST only.
    - Requires an authenticated user.
    - Ends the authenticated session using Flask-Login.
    - Redirects to /login.
    """
    logout_user()
    return redirect(url_for("login"))


@app.route("/chat")
@login_required
def chat():
    """
    CHAT ROUTE (/chat):
    - Requires an authenticated user.
    - Retrieves the 50 most recent messages from the database.
    - Orders messages newest to oldest, using message ID as a secondary sort.
    - Reverses the results so they display oldest to newest.
    - Renders chat.html with the retrieved messages.
    """
    messages = (
        Message.query
        .order_by(Message.created_at.desc(), Message.id.desc())
        .limit(50)
        .all()
    )
    messages.reverse()
    return render_template("chat.html", messages=messages)
```
