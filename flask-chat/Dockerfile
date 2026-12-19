FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

RUN groupadd --gid 1000 flaskchat \
    && useradd --uid 1000 --gid 1000 --no-create-home flaskchat

COPY --chown=1000:1000 app/ /app/

USER 1000:1000

EXPOSE 8000

CMD ["gunicorn", "--worker-class", "gthread", "--workers", "1", "--threads", "100", "--bind", "0.0.0.0:8000", "app:app"]
