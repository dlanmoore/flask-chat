import os
from dotenv import load_dotenv
from flask import Flask, render_template, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import InputRequired, Length, ValidationError

load_dotenv() # Loads variables from inside .env

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db' # Connect app.py to database.db
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY') # Load the secret key into config
db = SQLAlchemy(app) # Create the DB instance

class User(db.Model, UserMixin):
    """
    Represents a registered user in the database.

    Attributes:
        id (int): Primary key identifier for the user.
        username (str): Unique username (max 20 characters, required).
        password (str): Hashed password string (max 256 characters, required).
    """
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    password = db.Column(db.String(256), nullable=False)

class RegisterForm(FlaskForm):
    """
    Represents a user registration form.

    Attributes:
        username (StringField): Username input (4–20 characters, required).
        password (PasswordField): Password input (6–256 characters, required).
        submit (SubmitField): Form submission button.
    """
    username = StringField(
        'Username',
        validators=[InputRequired(), Length(min=4, max=20)],
        filters=[lambda x: x.strip() if x else x],
        render_kw={"placeholder": "Username"}
    )
    password = PasswordField(
        'Password',
        validators=[InputRequired(), Length(min=6, max=256)],
        render_kw={"placeholder": "Password"}
    )
    submit = SubmitField('Register')

    def validate_username(self, username):
        existing_user = User.query.filter_by(username=username.data).first()

        if existing_user:
            raise ValidationError('This username has already been taken, please pick another.')

class LoginForm(FlaskForm):
    """
    Represents a user login form.

    Attributes:
        username (StringField): Username input (4–20 characters, required).
        password (PasswordField): Password input (6–256 characters, required).
        submit (SubmitField): Form submission button.
    """
    username = StringField(
        'Username',
        validators=[InputRequired(), Length(min=4, max=20)],
        filters=[lambda x: x.strip() if x else x],
        render_kw={"placeholder": "Username"}
    )
    password = PasswordField(
        'Password',
        validators=[InputRequired(), Length(min=6, max=256)],
        render_kw={"placeholder": "Password"}
    )
    submit = SubmitField('Login')

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    return render_template('login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    return render_template('register.html', form=form)

if __name__ == '__main__':
    app.run(debug=True)