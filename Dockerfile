FROM python:3.14-slim

RUN mkdir /app
WORKDIR /app

COPY . /app/

RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8000

CMD ["gunicorn", "buddy_reads.wsgi", "--bind", "0.0.0.0:8000"]