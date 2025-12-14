#!/bin/bash

docker rm -f terminal_logger_case4 2>/dev/null

docker build -t terminal_logger_case4:latest .

if [ $? -ne 0 ]; then
    exit 1
fi

echo "Starting terminal logger container..."
docker run -it \
    --name terminal_logger_case4 \
    --rm \
    -v $(pwd)/logs:/logs \
    terminal_logger_case4:latest
