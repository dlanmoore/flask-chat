# Flask Director
A URL shortening application built with Flask, featuring custom link aliases, a way to visit links using a GUI, a way to visit links directly from the URL and persistent link storage in a SQLite3 database. The website is self-hosted on a Steam Deck using Gunicorn as the WSGI HTTP server and uses Cloudflare Tunnels to securely route external traffic to the application.

## Features:
- **Custom Alias Creation:** Users can choose a destination URL and a unique alias to built their own shortened link.
- **A GUI for visiting links:** Users can visit links through using a GUI webpage if more comfortable.
- **URL Redirection:** Users can also visit links directly through the URL to be redirected instantly without the use of a GUI.
- **Persistent Message Storage:** Links are stored in an SQLite3 database and remain available between sessions.
- **Input Validation:** Destination URLs and link aliases are validated to prevent invalid input.
- **Cross-site Request Forgery Protection:** Flask-WTF provides protection against CSRF.

## Deployment Instructions:

```bash
# Clone repository
git clone https://github.com/dlanmoore/flask-director.git
cd flask-director

# Create environment file
nano .env

# Create persistent storage
mkdir -p ~/flask-director/data

# Build container image
docker build -t flask-director .

# Run container
docker run -d \
  --name flask-director \
  --restart unless-stopped \
  -p 8000:8000 \
  -v ~/flask-director/data:/app/instance \
  --env-file .env \
  flask-director
```

## TODO:

- **COMPLETED:** Add a 404 page.
- Add rate limiting.
- **COMPLETED:** Implement a Dockerfile
- **COMPLETED:** Add link expiry
  
## Known Issues:
- No known issues as of 2026-12-15

#

Hosted at [director.dylanmoore.uk](https://director.dylanmoore.uk)
