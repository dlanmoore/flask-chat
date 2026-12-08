# Minimal Real-Time Chat

A bare-bones Flask + Socket.IO chat app with no CSS.

## What is included

- Registration and login with bcrypt password hashing
- CSRF-protected forms
- Session-based authentication
- Authenticated Socket.IO connections
- Server-side message validation and length limits
- SQLite message storage
- The login error `Incorrect username or password` for either a wrong username or a wrong password

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Generate a secret key and put it in `.env`:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

## Run

```powershell
python app.py
```

Then open http://127.0.0.1:5000.

## Security notes

This is a minimal baseline, not a production-hardened deployment.

- Passwords are hashed with bcrypt.
- All forms use CSRF protection.
- Session cookies are HTTP-only and `SameSite=Lax`.
- Socket.IO connections are rejected unless the user is logged in.
- Messages are length-limited and rendered as text, not HTML.
- Set `SESSION_COOKIE_SECURE=1` when serving over HTTPS.
- For production, use a proper WSGI/Socket.IO server, HTTPS, and add rate limiting.
