FROM python:3.14-slim

RUN mkdir /app
WORKDIR /app

COPY . /app/
COPY .env /app/

RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8000

ENTRYPOINT ["python", "/app/docker-entrypoint.py"]