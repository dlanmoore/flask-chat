from flask_login import current_user
from flask_socketio import emit

from .extensions import db, socketio
from .models import Message


TIMESTAMP_FORMAT = '%Y-%m-%d %H:%M'


@socketio.on('connect')
def handle_connect():
    # Reject socket connections from users who are not logged in.
    if not current_user.is_authenticated:
        return False


@socketio.on('send_message')
def handle_send_message(data):
    if not current_user.is_authenticated:
        return

    content = (data.get('content') if isinstance(data, dict) else '') or ''
    content = content.strip()
    if not content:
        return

    message = Message(user_id=current_user.id, content=content)
    db.session.add(message)
    db.session.commit()

    emit('message', {
        'username': current_user.username,
        'content': message.content,
        'created_at': message.created_at.strftime(TIMESTAMP_FORMAT),
    }, broadcast=True)
