FROM python:3.12-slim
LABEL org.opencontainers.image.source="https://github.com/blureshot/aintai-mcp" \
      org.opencontainers.image.url="https://aintai.io/" \
      org.opencontainers.image.licenses="MIT" \
      io.modelcontextprotocol.server.name="io.github.blureshot/aintai-mcp"
COPY --from=ghcr.io/astral-sh/uv:0.9.18 /uv /bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-cache
COPY server.py .
USER 65534
ENTRYPOINT ["/app/.venv/bin/python", "-B", "server.py"]
