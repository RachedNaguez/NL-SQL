FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY pyproject.toml ./
COPY src/ src/
COPY start.py ./

RUN uv pip install --system --no-cache .

EXPOSE 8000

CMD ["python", "start.py"]
