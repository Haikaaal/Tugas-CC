FROM nginx:1.20-alpine

RUN apk update && apk add --no-cache \
    php8-fpm \
    php8 \
    php8-pdo \
    php8-pdo_sqlite \
    php8-sqlite3 \
    php8-json \
    php8-session \
    supervisor \
    sqlite \
    curl

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY supervisord.conf /etc/supervisord.conf
COPY start.sh /start.sh

COPY app/ /var/www/html/

RUN chmod +x /start.sh && \
    chown -R nginx:nginx /var/www/html && \
    mkdir -p /var/www/html/data && \
    chmod 777 /var/www/html/data && \
    sed -i 's/user = nobody/user = nginx/' /etc/php8/php-fpm.d/www.conf && \
    sed -i 's/group = nobody/group = nginx/' /etc/php8/php-fpm.d/www.conf

RUN mkdir -p /var/lib/sqlite && chmod 777 /var/lib/sqlite

EXPOSE 80

ENTRYPOINT ["/start.sh"]
