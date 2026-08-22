FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH="/app:${PYTHONPATH}"

WORKDIR /app

COPY pyproject.toml ./
COPY app/resources/ resources/


RUN pip install --upgrade pip uv \
    && uv pip install --system -e .

ARG DEV=false
RUN if [ "$DEV" = "true" ]; then uv pip install --system -e ".[dev]"; fi
RUN sed -i 's/\r//' resources/start_server \
    && chmod +x resources/start_server
COPY . .
CMD ["sh", "resources/start_server"]