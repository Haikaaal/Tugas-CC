#!/bin/bash

docker stop todo-app 2>/dev/null || true
docker rm todo-app 2>/dev/null || true

if [ -z "$(docker images -q todo-app:latest 2> /dev/null)" ]; then
    docker build -t todo-app .
fi

docker run -d \
    --name todo-app \
    -p 8080:80 \
    todo-app

