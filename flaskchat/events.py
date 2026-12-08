from flask_login import current_user
from flask_socketio import emit, join_room, leave_room
from flask_socketio import rooms as socket_rooms

from .extensions import db, socketio
from .models import Message
from .rooms import ROOM_IDS, parse_room, room_channel


TIMESTAMP_FORMAT = '%Y-%m-%d %H:%M'
MAX_MESSAGE_LENGTH = 2000


def _requested_room(data):
    """Read and validate a room number from an event payload."""
    value = data.get('room') if isinstance(data, dict) else None
    return parse_room(value)


@socketio.on('connect')
def handle_connect():
    # Reject socket connections from users who are not logged in.
    if not current_user.is_authenticated:
        return False


@socketio.on('join_room')
def handle_join_room(data):
    if not current_user.is_authenticated:
        return

    room = _requested_room(data)
    if room is None:
        return

    # A socket only listens to one chat room at a time.
    for other in ROOM_IDS:
        if other != room:
            leave_room(room_channel(other))

    join_room(room_channel(room))


@socketio.on('send_message')
def handle_send_message(data):
    if not current_user.is_authenticated:
        return

    room = _requested_room(data)
    if room is None or room_channel(room) not in socket_rooms():
        return

    content = (data.get('content') if isinstance(data, dict) else '') or ''
    content = content.strip()
    if not content or len(content) > MAX_MESSAGE_LENGTH:
        return

    message = Message(user_id=current_user.id, room=room, content=content)
    db.session.add(message)
    db.session.commit()

    emit('message', {
        'username': current_user.username,
        'content': message.content,
        'created_at': message.created_at.strftime(TIMESTAMP_FORMAT),
        'room': room,
    }, to=room_channel(room))
