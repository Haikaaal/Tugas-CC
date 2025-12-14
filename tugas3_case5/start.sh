#!/bin/sh

/usr/bin/php8 /var/www/html/init-db.php

# Fix database permissions after creation
chown -R nginx:nginx /var/www/html/data/
chmod 664 /var/www/html/data/todos.db

exec supervisord -c /etc/supervisord.conf
