#!/bin/sh
set -e

if [ "$1" = "pytest" ]; then
  shift
  exec pytest "$@"
fi

echo "Waiting for Elasticsearch..."
until curl -sf "${ELASTICSEARCH_URL}/_cluster/health" >/dev/null; do
  sleep 2
done

flask db upgrade

if [ ! -f /app/instance/.initialized ]; then
  echo "Loading documents from CSV..."
  flask load-documents posts.csv
  touch /app/instance/.initialized
else
  echo "Syncing Elasticsearch index..."
  flask index-documents
fi

echo "Starting SearchAPI..."
exec hypercorn flask_app:app --bind 0.0.0.0:5000
