#!/bin/sh
set -e # Stop container if there is an error
python manage.py migrate --noinput
exec gunicorn buddy_reads.wsgi:application \
     --bind 0.0.0.0:8000 --workers 2 --access-logfile -