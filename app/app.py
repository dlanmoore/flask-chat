import os
from datetime import datetime, timezone
from dotenv import load_dotenv
from flask import Flask, abort, flash, redirect, render_template, url_for, request
from flask_bcrypt import Bcrypt
from flask_login import (
    LoginManager,
    UserMixin,
    current_user,
    login_required,
    login_user,
    logout_user,
)
from flask_socketio import SocketIO, emit, join_room, leave_room
from flask_socketio import rooms as socket_rooms
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect, FlaskForm
# UPDATED FOR DEPLOYMENT: ADD RATE LIMITING
from flask_limiter import Limiter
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

# UPDATED FOR DEPLOYMENT: STORE DATABASE IN DATA DIRECTORY
DATABASE_PATH = os.environ.get("DATABASE_PATH", os.path.join(BASE_DIR, "database.db"))

# Create a new Flask application and set the Flask configurations
# SQLALCHEMY_DATABASE_URI: where SQLAlchemy stores and accesses the DB
# SQLALCHEMY_TRACK_MODIFICATIONS: do not store any modifications in memory
# SESSION_COOKIE_HTTPONLY: prevent JS from accessing session cookie (protects against attacks)
# SESSION_COOKIE_SAMESITE: restricts when browsers can send the session cookie (protects against attacks)
# SESSION_COOKIE_SECURE: Session cookie can only be sent over HTTPS not HTTP
app = Flask(__name__)
app.config.update(
    SECRET_KEY=SECRET_KEY,
    SQLALCHEMY_DATABASE_URI=f"sqlite:///{DATABASE_PATH}",
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=1
)

# UPDATE FOR DEPLOYMENT: ADD RATE LIMITING (PART 2)
def get_rate_limit_key():
    if request.remote_addr in {"127.0.0.1", "::1"}:
        return request.headers.get("CF-Connecting-IP") or request.remote_addr
    return request.remote_addr or "unknown"


limiter = Limiter(key_func=get_rate_limit_key, app=app, storage_uri="memory://",)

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
ROOM_IDS = tuple(range(1, 9))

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
    password = db.Column(db.String(255), nullable=False)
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
room = Stores the room ID where the message was sent, default is room 1, cannot be NULL
content = Must not exceed MAX_MESSAGE_LENGTH and it cannot be NULL
timestamp = "db.DateTime" Designed to store date and time values
            "nullable=False" Cannot be NULL
            "default=lambda..." Runs a function to retrieve the current date and time
"""
class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    room = db.Column(db.Integer, nullable=False, default=1, server_default='1')
    content = db.Column(db.String(MAX_MESSAGE_LENGTH), nullable=False)
    timestamp = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

"""
REGISTER FORM DEFINITION
Inherits from FlaskForm in Flask-WTF

Defines the registration class and its validation rules to be instantiated later
"""
class RegisterForm(FlaskForm):                                                          # FlaskForm is a base class provided by Flask-WTF to give Flask integration & CSRF protection
    username = StringField(                                                             # username is the variable for the StringField, StringField creates standard HTML text input 
        "Username",                                                                     # Username is the label for the StringField that gets rendered by WTForms in the HTML
        validators=[                                                                    # Validators define rules that the input must satisfy
            InputRequired(),                                                            # 1: Cannot be empty
            Length(min=MIN_USERNAME_LENGTH, max=MAX_USERNAME_LENGTH),                   # 2: Must sit within defined character lengths (server-side)
            Regexp(                                                                     #
                r"^[A-Za-z0-9_]+$",                                                     # 3: Must fit within the boundaries of the regular expression
                message="Username may only contain letters, numbers and underscores.",  #    If it doesnt, add error message to WTForms field errors for Jinja2 to display
            ),                                                                          #
        ],                                                                              # FILTERS (requires function input)
        filters=[lambda value: value.strip() if value else value],                      # Strip the whitespace of the input, if the input exists.
        render_kw={                                                                     # RENDER_KW (render leyword arguments): a dict of HTML attributes to be rendered when the form is
            "placeholder": "Username",                                                  # Displays placeholder text for "username" variable
            "autocomplete": "username",                                                 # Attempts to autocomplete the input on the client-side using saved browser information
            "maxlength": MAX_USERNAME_LENGTH,                                           # Maxlength sets the maximum amount of characters to be accepted into the StringField (client-side)
        },                                                                              #
    )                                                                                   #
    password = PasswordField(                                                           # password is the variable for the PasswordField, PasswordField creates standard HTML masked password input
        "Password",                                                                     # Password is the label for the PasswordField that gets rendered by WTForms in the HTML
        validators=[                                                                    # Validators define rules that the input must satisfy
            InputRequired(),                                                            # 1: Cannot be empty
            Length(min=MIN_PASSWORD_LENGTH, max=MAX_PASSWORD_LENGTH),                   # 2: Must sit within defined character lengths (server-side)
        ],                                                                              #
        render_kw={                                                                     # RENDER_KW (render keyword arguments): a dict of HTML attributes to be rendered when the form is
            "placeholder": "Password",                                                  # Displays placeholder text for "password" variable
            "autocomplete": "new-password",                                             # Tells the browser this field is for creating a NEW password, helping password managers offer password generation.
            "maxlength": MAX_PASSWORD_LENGTH,                                           # Maxlength sets the maximum amount of characters to be accepted into the PasswordField (client-side)
        },                                                                              #
    )                                                                                   #
    submit = SubmitField("Register")                                                    # Creates a SubmitField button labelled "Register" to submit the form

"""
LOGIN FORM DEFINITION
Inherits from FlaskForm in Flask-WTF

Defines the login class and its validation rules to be instantiated later
"""
class LoginForm(FlaskForm):                                                             # FlaskForm is a base class provided by Flask-WTF to give Flask integration & CSRF protection
    username = StringField(                                                             # username is the variable for the StringField, StringField creates standard HTML text input
        "Username",                                                                     # Username is the label for the StringField that gets rendered by WTForms in the HTML
        validators=[                                                                    # Validators define rules that the input must satisfy
            InputRequired(),                                                            # 1. Cannot be empty
            Length(max=MAX_USERNAME_LENGTH, min=MIN_USERNAME_LENGTH),                   # 2. Must sit within the defined character lengths (server-side)
        ],                                                                              # FILTERS (requires function input)
        filters=[lambda value: value.strip() if value else value],                      # Strip the whitespace of the input, if the input exists.
        render_kw={                                                                     # RENDER_KW (render keyword arguments): a dict of HTML attributes to be rendered when the form is
            "placeholder": "Username",                                                  # Displays placeholder text for "username" variable
            "autocomplete": "username",                                                 # Attempts to autocomplete the input on the client-side using saved browser information
            "maxlength": MAX_USERNAME_LENGTH,                                           # Maxlength sets the maximum amount of characters to be accepted into the StringField (client-side)
        },                                                                              # 
    )                                                                                   #
    password = PasswordField(                                                           # password is the variable for the PasswordField, PasswordField creates standard HTML masked password input
        "Password",                                                                     # Password is the label for the PasswordField that gets rendered by WTForms in the HTML
        validators=[                                                                    # Validators define rules that the input must satisfy
            InputRequired(),                                                            # 1. Cannot be empty
            Length(min=MIN_PASSWORD_LENGTH, max=MAX_PASSWORD_LENGTH),                   # 2. Must sit within defined character limits (server-side)
        ],                                                                              #
        render_kw={                                                                     # RENDER_KW (render keyword arguments): a dict of HTML attributes to be rendered when the form is
            "placeholder": "Password",                                                  # Displays placeholder text for "password" varialbe
            "autocomplete": "current-password",                                         # Tells the browser this field is for creating a NEW password, helping password managers offer password generation.
            "maxlength": MAX_PASSWORD_LENGTH,                                           # Maxlength sets the maximum amount of characters to be accepted into the PasswordField (client-side)
        },                                                                              #
    )                                                                                   #
    submit = SubmitField("Login")                                                       #  Creates a SubmitField button labelled "Register" to the submit form

"""
Return the Socket.IO channel name for a room number
"""
def room_channel(room):                                                                 # Format a number into a room number
    return f"room-{room}"                                                               # Return the room number

"""
Returns a valid room number, or None when the value is invalid
"""
def parse_room(value):                                                                  # Validate and convert a room ID
    try:                                                                                # TRY TO
        room = int(value)                                                               # convert the value provided into a room code (cast conversion to int)
    except (TypeError, ValueError):                                                     # BUT IF it is the wrong type, or the data is not valid for that operation
        return None                                                                     # Terminate the function
                                                                                        # IF SUCCESSFUL
    return room if room in ROOM_IDS else None                                           # Return the room code (only if it is in the ROOM_IDS)

"""
Read and validate a room number from an event payload
"""
def _requested_room(data):                                                              # Function is an internal helper function (underscore prefix)
    value = data.get("room") if isinstance(data, dict) else None                        # If the data provided is in a dict, get the value from the key "room", else return None
    return parse_room(value)                                                            # Return the value from the key "room" to be parsed

"""
LOGIN MANAGER USER LOADER FUNCTION
"""
@login_manager.user_loader                                                              # Retrieve a user from the database
def load_user(user_id):                                                                 # Function requires a user id
    try:                                                                                #
        return db.session.get(User, int(user_id))                                       # Returns the user object
    except (TypeError, ValueError):                                                     #
        return None                                                                     # If not found, return None

"""
INDEX PAGE ROUTE
"""
@app.route("/")                                                                         # Decorator for the index function
def index():                                                                            #
    return render_template("index.html")                                                # Send user to the index page

"""
REGISTER PAGE ROUTE
"""
@app.route("/register", methods=["GET", "POST"])                                        # Decorator for the register function
@limiter.limit("3 per hour", methods=["POST"])                                          # Limits 3 registrations per hour per IP
def register():                                                                         #
    if current_user.is_authenticated:                                                   # If the current user is logged in
        return redirect(url_for("dashboard"))                                           # Then redirect them to the dashboard page
                                                                                        #
    form = RegisterForm()                                                               # Create an instance of the RegisterForm class
    if form.validate_on_submit():                                                       # If the form is submitted and valid
        user = User(                                                                    # Create a new user object from the User class
            username=form.username.data,                                                # Set the username to the form's username data field
            password=bcrypt.generate_password_hash(form.password.data).decode("utf-8"), # Hash the password and decode it to a string from a bytes object
        )                                                                               #
        db.session.add(user)                                                            # Add the new user to the database session (staging area)
                                                                                        #
        try:                                                                            #
            db.session.commit()                                                         # Try to commit the staged changes to the DB
        except IntegrityError:                                                          # If the data is inaccurate
            db.session.rollback()                                                       # Rollback the DB to its prior state
            flash("Username is already taken.", "error")                                # and store a temporary error message in the session data to be parsed with Jinja2
        else:                                                                           # 
            flash("Account created. Please log in.", "success")                         # Else store a temporary success message in the session data ready to be parsed with Jinja2
            return redirect(url_for("login"))                                           # and redirect them to the login page (it was successful)
                                                                                        #
    return render_template("register.html", form=form)                                  # Else render the register page (it was unsuccessful)

"""
LOGIN PAGE ROUTE
"""
@app.route("/login", methods=["GET", "POST"])                                           # Decorator for the login function
@limiter.limit("5 per minute", methods=["POST"])					# Limits 5 login attempts per minute per IP
def login():                                                                            #
    if current_user.is_authenticated:                                                   # If the current user is logged in
        return redirect(url_for("dashboard"))                                           # Then redirect them to the dashboard page
                                                                                        #
    form = LoginForm()                                                                  # Create an instance of the LoginForm class
    if form.validate_on_submit():                                                       # If the form is submitted and valid
        user = User.query.filter_by(username=form.username.data).first()                # Then set the username to the form's username data field
                                                                                        #
        if user and bcrypt.check_password_hash(user.password, form.password.data):      # If user exists, check whether their entered password matches the hashed password stored in the DB
            login_user(user)                                                            # If yes, login the user by storing their ID in the session and mark them as authenticated
            return redirect(url_for("dashboard"))                                       # And redirect them to the dashboard
        else:                                                                           #
            flash("Incorrect username or password", "error")                            # Else the data was incorrect, and store a temporary error message in the session data ready to be parsed with Jinja2
                                                                                        #
    return render_template("login.html", form=form)                                     # Else the user did not attempt to login or the validation failed, so show them the login page

"""
LOGOUT PAGE ROUTE
"""
@app.route("/logout")                                                                   # Decorator for the logout route (only accept POST requests)
@login_required                                                                         # Cannot access this function without being authenticated (unauthed users get sent to login as configured in Flask-Login)
def logout():                                                                           #
    logout_user()                                                                       # Logout the user (clear user session data)
    return redirect(url_for("login"))                                                   # Redirect them to the login page

"""
DASHBOARD PAGE ROUTE
"""
@app.route("/dashboard")                                                                # Decorator for the dashboard route
@login_required                                                                         # Cannot access this function without being authenticated (unauthed users get sent to login as configured in Flask-Login)
def dashboard():                                                                        #
    return render_template("dashboard.html", rooms=ROOM_IDS)                            # Load the dashboard page

"""
CHAT REDIRECT ROUTE
"""
@app.route("/chat")                                                                     #
@login_required                                                                         # A user must be authenticated to access this route
def chat():                                                                             #
    return redirect(url_for("room", room=1))                                            # Redirect the user to the default room, room 1

"""
CHAT PAGE ROUTE
"""
@app.route('/chat/<int:room>')                                                          # chat/3 means send the user to room 3 
@login_required                                                                         # A user must be authenticated to access this route
def room(room):                                                                         #
    if parse_room(room) is None:                                                        # If the room cannot be verified
        abort(404)                                                                      # Return a 404
                                                                                        #
    messages = (                                                                        # Get the newest 50 messages
        Message.query                                                                   # Query the DB for messages
        .filter_by(room=room)                                                           # in your current room
        .order_by(Message.timestamp.desc(), Message.id.desc())                          # ordered by timestamp descending (with id descending as a tie-breaker)
        .limit(50)                                                                      # only collect the last 50
        .all()                                                                          # and execute the query to get all results (return in a list)
    )                                                                                   #
    messages.reverse()                                                                  # Reverse them so the newest appear at the bottom
                                                                                        #
    return render_template(                                                             # Now render the template for
        'chat.html',                                                                    # chat.html and pass in
        messages=messages,                                                              # the messages
        room=room,                                                                      # the room
        #rooms=ROOM_IDS,                                                                # and the room IDs
    )                                                                                   # END

"""
SOCKET IO CONNECTION
"""
@socketio.on("connect")                                                                 # Listen for the INCOMING event "connect" (predefined event)
def handle_connect():                                                                   # A function that executes when the event is received
    return current_user.is_authenticated                                                # Return True if authenticated (allowing the socket connection), or False (rejecting it)

"""
SOCKET IO JOIN ROOM
"""
@socketio.on("join_room")                                                               # Listen for the INCOMING event "join_room" (custom event)
def handle_join_room(data):                                                             # A function that executes when the event is received
    if not current_user.is_authenticated:                                               # If the user is not authenticated,
        return None                                                                     # Terminate the function
                                                                                        #
    room = _requested_room(data)                                                        # Else we can get the room the user requested to join
    if room is None:                                                                    # And check if it exists
        return None                                                                     # If not, terminate the function
                                                                                        #
    for other in ROOM_IDS:                                                              # Iterate through all other ROOM_IDS
        if other != room:                                                               # If it is not the room you wanted to join
            leave_room(room_channel(other))                                             # Leave the room (just in case you were still connected)
                                                                                        #
    join_room(room_channel(room))                                                       # Join the requested room

"""
SOCKET IO SEND MESSAGE
"""
@socketio.on("send_message")                                                            # Listen for the INCOMING event "send_message" (custom event)
def handle_send_message(data):                                                          # A function that executes when the event is received
    if not current_user.is_authenticated:                                               # If the user is not authenticated,
        return None                                                                     # Terminate the function
                                                                                        #
    room = _requested_room(data)                                                        # Get the room
    if room is None or room_channel(room) not in socket_rooms():                        # If not in a room or if the room is not valid
        return None                                                                     # Terminate the function
                                                                                        #
    content = (data.get("content") if isinstance(data, dict) else "") or ""             # Retrieve the value associated with the "content" key if data is a dictionary; otherwise use an empty string (also default to empty string if the value is falsy)
    content = content.strip()                                                           # Strip the received content of trailing whitespace at either end
    if not content or len(content) > MAX_MESSAGE_LENGTH:                                # If there is no content, or the size of the content exceeds the MAX_MESSAGE_LENGTH,
        return None                                                                     # Terminate the function
                                                                                        #
    message = Message(user_id=current_user.id, room=room, content=content)              # Create a new message (using the Message class) using the users ID, the room and the received content
    db.session.add(message)                                                             # Add the message to the database session (staging area)
    db.session.commit()                                                                 # Commit the DB's staging area
                                                                                        #
    emit(                                                                               # Send the OUTGOING event (and its data) to all connected clients
        "message",                                                                      # Send the OUTGOING event called message
        {                                                                               #
            "username": current_user.username,                                          # The username is the current users username
            "content": message.content,                                                 # The content is the content received earlier
            "timestamp": message.timestamp.strftime("%Y-%m-%d %H:%M"),                  # Converts the message's datetime value into a formatted string
            "room": room,                                                               # Send the message to the correct room
        },                                                                              #
        to=room_channel(room),                                                          # Send the event out to all connected clients in the correct room
    )                                                                                   # END

with app.app_context():                                                                 # Create an application context so Flask-SQLAlchemy can access the application
    db.create_all()                                                                     # Create all database tables defined by the models if they don't already exist

if __name__ == "__main__":                                                              # Only execute this code when this file is run directly
    socketio.run(                                                                       # Start the Flask-SocketIO server following with these arguments
        app,                                                                            # Run the flask app
        debug=os.environ.get("FLASK_DEBUG", "0") == "1",                                # Enable debug mode if the FLASK_DEBUG environment variable is set to "1"
        allow_unsafe_werkzeug=True,                                                     # Allow the Werkzeug development server to be used for automatic code reloading
    )                                                                                   # END
