from flask import Blueprint, abort, render_template
from flask_login import login_required
from sqlalchemy import func

from .extensions import db
from .models import Message
from .rooms import ROOM_IDS, ROOM_NAMES, parse_room


main = Blueprint('main', __name__)


@main.route('/')
def home():
    return render_template('home.html')


@main.route('/dashboard', methods=['GET', 'POST'])
@login_required
def dashboard():
    counts = dict(
        db.session.query(Message.room, func.count(Message.id))
        .group_by(Message.room)
        .all()
    )

    rooms = [
        {
            'id': room,
            'name': ROOM_NAMES[room],
            'count': counts.get(room, 0),
        }
        for room in ROOM_IDS
    ]

    return render_template('dashboard.html', rooms=rooms)


@main.route('/chat/<int:room>')
@login_required
def room(room):
    if parse_room(room) is None:
        abort(404)

    messages = (
        Message.query
        .filter_by(room=room)
        .order_by(Message.created_at.desc(), Message.id.desc())
        .limit(50)
        .all()
    )
    messages.reverse()

    return render_template(
        'chat.html',
        messages=messages,
        room=room,
        rooms=ROOM_IDS,
    )
