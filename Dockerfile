# syntax=docker/dockerfile:1.7
FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml ./
COPY hivebox ./hivebox

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -e .

ENTRYPOINT ["hivebox-version"]


