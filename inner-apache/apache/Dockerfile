FROM php:8.3-apache

COPY ports.conf /etc/apache2/ports.conf
COPY 000-default.conf /etc/apache2/sites-available/000-default.conf
COPY uploads.ini /usr/local/etc/php/conf.d/uploads.ini
COPY public/ /var/www/html/

EXPOSE 8080
