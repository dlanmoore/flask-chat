# Flask Chat
A real-time chat application built with Flask, featuring user authentication, multiple chat rooms, persistent storage in a SQLite3 database, live messaging via SocketIO, and secure password hashing with Bcrypt. The website is self-hosted on a Steam Deck using Gunicorn as the WSGI HTTP server and uses Cloudflare Tunnels to securely route external traffic to the application.

## Features:
- **Secure User Authentication:** Users can register and log in securely using password hashing with Bcrypt.
- **Real-Time Messaging:** Messages are sent and received instantly using Flask-SocketIO.
- **Multiple Chat Rooms:** Users can join and switch between separate chat rooms.
- **Persistent Message Storage:** Messages are stored in an SQLite3 database and remain available between sessions.
- **Session Management:** Flask-Login manages user sessions and protects authenticated routes.
- **Input Validation:** Forms and message submissions are validated to prevent invalid input.
- **Cross-site Request Forgery Protection:** Flask-WTF provides protection against CSRF.
  
## Deployment Instructions:

```bash
# Clone repository
git clone https://github.com/dlanmoore/flask-chat.git
cd flask-chat

# Create environment file
nano .env

# Build container image
docker build -t flask-chat .

# Run container
docker run -d \
  --name flask-chat \
  --restart unless-stopped \
  -p 8000:8000 \
  --env-file .env \
  flask-chat
```


## TODO:

- Add a password reset route.
- Add a 404 page.
- Add webpages for route limiting.
  
## Known Issues:

- **FIXED: 12/12/2026**\
Logged-in users are now redirected to the dashboard when visiting the index page, instead of being shown the landing page.

- **13/12/2026**\
Flashed errors do not work as intended when used in the login and register forms.

#

Hosted at [chat.dylanmoore.uk](https://chat.dylanmoore.uk)
