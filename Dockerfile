FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY pyproject.toml README.md .env.example ./
RUN pip install --no-cache-dir --upgrade pip && python - <<'PY'
import subprocess
import tomllib
from pathlib import Path

pyproject = tomllib.loads(Path("pyproject.toml").read_text())
deps = pyproject["project"]["dependencies"]
subprocess.run(["pip", "install", "--no-cache-dir", *deps], check=True)
PY
COPY app ./app
COPY scripts ./scripts
COPY data ./data
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
