FROM python:3.12-slim
RUN useradd --create-home --shell /bin/bash agent \
    && mkdir -p /app \
    && chown agent:agent /app
WORKDIR /app
COPY clip.wav /app/clip.wav
