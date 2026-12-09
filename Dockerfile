FROM python:3.14-slim

RUN mkdir /app
WORKDIR /app

COPY . /app/
COPY .env /app/

RUN sed -i 's/\r$//' /app/docker-entrypoint.sh && chmod +x /app/docker-entrypoint.sh
RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8000

CMD ["/app/docker-entrypoint.sh"]