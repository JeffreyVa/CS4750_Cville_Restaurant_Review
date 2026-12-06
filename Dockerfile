FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# mysqlclient needs a C compiler and the MySQL client library to install.
RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc pkg-config default-libmysqlclient-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY cvillerestaurants/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY cvillerestaurants/ .

# Gather CSS and images into /app/staticfiles for WhiteNoise. collectstatic
# doesn't touch the database; the dummy values only let settings.py load.
RUN DJANGO_SECRET_KEY=collectstatic-only DB_USER=unused DB_PASSWORD=unused \
    python manage.py collectstatic --noinput

# Cloud Run provides $PORT (8080).
CMD exec gunicorn cvillerestaurants.wsgi:application \
    --bind :$PORT --workers 2 --threads 4 --timeout 60
