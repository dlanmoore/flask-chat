from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import InputRequired, Length, ValidationError

from .models import User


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
