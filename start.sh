#!/bin/sh
set -e

# Render entrega host, puerto, base y credenciales por separado.
# Spring Boot necesita una URL JDBC, así que la construimos aquí.
if [ -z "$DB_URL" ] && [ -n "$DB_HOST" ]; then
  export DB_URL="jdbc:postgresql://${DB_HOST}:${DB_PORT}/${DB_NAME}"
fi

# Neon y otros proveedores externos suelen exigir SSL.
if [ -n "$DB_SSLMODE" ] && [ -n "$DB_URL" ]; then
  export DB_URL="${DB_URL}?sslmode=${DB_SSLMODE}"
fi

exec java -jar /app/app.jar
