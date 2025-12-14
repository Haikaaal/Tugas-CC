FROM python:3.11-alpine

RUN apk update && apk add --no-cache \
    bash \
    ncurses \
    && rm -rf /var/cache/apk/*

WORKDIR /app

COPY scripts/terminal_logger.py /app/

RUN chmod +x /app/terminal_logger.py

RUN mkdir -p /logs

ENV PYTHONUNBUFFERED=1
ENV TERM=xterm-256color

VOLUME ["/logs"]

ENTRYPOINT ["python3", "/app/terminal_logger.py"]
