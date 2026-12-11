# Flask Chat

A Flask + Flask-SocketIO real-time chat application, kept in the repository as three study iterations:

- `v1-full/` — V1, the fully vibecoded version.
- `v1-minimal/` — V1 minimal, a slightly less vibecoded webapp without CSS, to study how the app works.
- `v2/` — a commented version of the app, written to be studied line by line.

Each version is standalone: it has its own `app.py` and templates. A `.env` with a `SECRET_KEY` is required (the versions load it with `python-dotenv`; `v1-minimal` and `v2` already ship one). `v1-minimal` also ships its own `README.md` with setup instructions.

## Repository layout

```
.
├── README.md
├── docs/
│   └── learnt.md
├── requirements.txt
├── v1-full/
│   ├── app.py
│   ├── flaskchat/
│   │   ├── __init__.py
│   │   ├── extensions.py
│   │   ├── models.py
│   │   ├── forms.py
│   │   ├── auth.py
│   │   ├── main.py
│   │   ├── events.py
│   │   ├── rooms.py
│   │   └── static/
│   │       └── style.css
│   └── templates/
│       ├── base.html
│       ├── home.html
│       ├── login.html
│       ├── register.html
│       ├── dashboard.html
│       └── chat.html
├── v1-minimal/
│   ├── app.py
│   ├── requirements.txt
│   ├── README.md
│   ├── templates/
│   │   ├── base.html
│   │   ├── login.html
│   │   ├── register.html
│   │   └── chat.html
│   └── (chat.db, .env)
└── v2/
    ├── app.py
    ├── .env
    └── templates/
        ├── base.html
        ├── dashboard.html
        ├── login.html
        └── register.html
```

## The three versions

### v1-full — the fully vibecoded version

The most complete iteration. The application is split into a `flaskchat` package instead of one big file:

- `flaskchat/__init__.py` — a `create_app()` factory: loads `.env`, creates the Flask app (with the `templates/` folder and instance path configured), initialises the extensions, registers the blueprints, imports the Socket.IO handlers, and creates the database tables. It also contains `_ensure_message_room_column()`, a small migration helper that adds the `room` column to databases created before rooms existed.
- `flaskchat/extensions.py` — the extension instances (`db`, `bcrypt`, `login_manager`, `socketio`) created without an app, following the init_app pattern.
- `flaskchat/models.py` — the `User` and `Message` models (`Message` has a `room` column), plus the `@login_manager.user_loader` callback.
- `flaskchat/forms.py` — the `RegisterForm` and `LoginForm` (FlaskForm + WTForms validators, filters and render keywords).
- `flaskchat/auth.py` — auth blueprint: `/login`, `/logout`, `/register`.
- `flaskchat/main.py` — main blueprint: `/` (home), `/dashboard`, `/chat/<int:room>`.
- `flaskchat/rooms.py` — 8 fixed rooms (1–8) shared by the routes, templates and socket handlers.
- `flaskchat/events.py` — Socket.IO handlers: `connect` (rejects unauthenticated connections), `join_room` (a socket listens to one room at a time), and `send_message` (validates room membership and message content, stores the message with its room, and emits it to the room channel).
- Templates: `base.html` defines blocks (`title`, `styles`, `scripts`, `content`); `dashboard.html` lists the rooms with message counts; `chat.html` joins the Socket.IO room from the browser, renders incoming messages and sends new ones.
- Styles: `flaskchat/static/style.css` (a retro "Wii U" themed stylesheet with design tokens, room/form/chat styling and responsive rules).

Entry point: `app.py` calls `create_app()` and runs the Socket.IO server.

### v1-minimal — the minimal webapp (no CSS)

A single-file version (`v1-minimal/app.py`, ~370 lines) that is slightly less vibecoded: no package, no rooms, and no CSS (the templates are unstyled). It contains the same core functionality as the other versions:

- Routes: `/`, `/register`, `/login`, `/logout` (POST), `/chat` (login required).
- Registration and login with bcrypt password hashing, CSRF-protected forms and session-based authentication.
- A single shared chat room (no room switching); messages are stored in SQLite and the 50 most recent are shown, oldest first.
- Socket.IO: connections are rejected unless the user is logged in; `send_message` validates the content (non-empty, stripped, max 2000 characters) and broadcasts to all connected clients.
- Wrong username or wrong password both produce the flash message `Incorrect username or password`.
- Validation rules: username 3–20 characters and letters/numbers/underscores only; password 8–128 characters.

### v2 — the commented version

A single-file version (`v2/app.py`) that mirrors the minimal version's functionality, but with a comment after nearly every line, explaining env loading, config keys, extension initialisation, model and form definitions, routes, socket handlers and database creation. The templates are skeletons: `base.html` has placeholder header/footer sections and a `styles` block, and the login/register templates render the WTForms fields manually with comments. The `/chat` route still references `chat.html`, but that template is not present yet.

Small differences from `v1-minimal`, which are part of what the study is about: `SESSION_COOKIE_SECURE=1` is hardcoded, the message column is `String(MAX_MESSAGE_LENGTH)` and is named `timestamp`, and the form constants differ (username min 2, password min 8 max 32).

## Setup (common)

Each version needs a `.env` file with a `SECRET_KEY`. Generate one with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

`.env` and `*.db` files are gitignored. Install the Flask stack (Flask, Flask-Bcrypt, Flask-Login, Flask-SocketIO, Flask-SQLAlchemy, Flask-WTF, python-dotenv, simple-websocket); the version spec is in `v1-minimal/requirements.txt`. (The root `requirements.txt` contains unrelated packages and is not used by the versions.) Then run the app from the version folder:

```bash
cd v1-minimal   # or v2, or v1-full
python app.py
```

The app listens on http://127.0.0.1:5000.

## Features common to all versions

- Registration and login with bcrypt password hashing.
- CSRF protection on all forms (Flask-WTF / CSRFProtect).
- Session-based authentication (Flask-Login) with strong session protection; session cookies are HTTP-only and `SameSite=Lax`. The secure-cookie setting differs between versions (env toggle in `v1-minimal`, hardcoded in `v2`).
- Protected routes (`@login_required`) and Socket.IO connections rejected unless the user is logged in.
- Real-time messaging via Socket.IO: new messages are broadcast to the connected clients; message content is validated (non-empty, stripped, max 2000 characters).
- SQLite storage; at most the 50 most recent messages are loaded per view.
- Duplicate usernames are rejected on registration.
- Message content is treated as plain text (never rendered as HTML).

## Further reading

- `v1-minimal/README.md` — setup instructions for the minimal version.
- `docs/learnt.md` — learning notes for the first iteration.
