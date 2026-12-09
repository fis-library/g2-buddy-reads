#!/bin/sh
python manage.py migrate
gunicorn buddy_reads.wsgi --bind 0.0.0.0:8000