FROM python:3.12-alpine3.24

# Mise a jour des bibliotheques systeme Alpine vulnerables.
RUN apk update \
    && apk add --no-cache --upgrade \
        busybox \
        busybox-binsh \
        ssl_client \
        krb5-libs \
        libcrypto3 \
        libssl3


ARG APP_VERSION=1.0.0
ARG APP_COLOR=blue

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080 \
    APP_VERSION=${APP_VERSION} \
    APP_COLOR=${APP_COLOR}

WORKDIR /app

COPY --chown=10001:10001 src/server.py /app/server.py

USER 10001:10001

EXPOSE 8080

CMD ["python", "/app/server.py"]
