from flaskchat import create_app
from flaskchat.extensions import socketio

app = create_app()

if __name__ == '__main__':
    socketio.run(app)
