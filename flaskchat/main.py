from flask import Blueprint, render_template
from flask_login import login_required

from .models import Message


main = Blueprint('main', __name__)


@main.route('/')
def home():
    return render_template('home.html')


@main.route('/dashboard', methods=['GET', 'POST'])
@login_required
def dashboard():
    return render_template('dashboard.html')


@main.route('/chat')
@login_required
def chat():
    messages = (
        Message.query
        .order_by(Message.created_at.desc(), Message.id.desc())
        .limit(50)
        .all()
    )
    messages.reverse()
    return render_template('chat.html', messages=messages)
