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

## Known Issues:

- **FIXED: 12/12/2026**\
Logged-in users are now redirected to the dashboard when visiting the index page, instead of being shown the landing page.

- **12/11/2026**\
Users have no way of resetting their passwords.

- **13/12/2026**\
Flashed errors do not work as intended when used in the login and register forms.

- **13/12/2026**\
Timestamp data is not accurate to timezones.

## Project Roadmap:
- Implement a password reset system.
- Introduce voice chat.
- Improve message and room management.

#

Hosted at [chat.dylanmoore.uk](https://chat.dylanmoore.uk)
