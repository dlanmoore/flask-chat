from datetime import datetime

from flask_login import UserMixin

from .extensions import db, login_manager


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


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


class Message(db.Model):
    """
    Represents a chat message sent by a user.

    Attributes:
        id (int): Primary key identifier for the message.
        user_id (int): ID of the user who sent the message.
        room (int): Room number the message belongs to.
        content (str): Text of the message.
        created_at (datetime): When the message was sent.
    """
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    room = db.Column(db.Integer, nullable=False, default=1, server_default='1')
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)

    user = db.relationship('User', backref=db.backref('messages', lazy=True))
