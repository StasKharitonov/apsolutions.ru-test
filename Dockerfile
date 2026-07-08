FROM python:3.12-slim

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN sed -i 's/\r$//' docker/entrypoint.sh \
    && chmod +x docker/entrypoint.sh \
    && mkdir -p /app/instance

ENV FLASK_APP=flask_app
ENV DATABASE_URL=sqlite:////app/instance/db.sqlite3
ENV ELASTICSEARCH_URL=http://elasticsearch:9200

EXPOSE 5000

ENTRYPOINT ["docker/entrypoint.sh"]
