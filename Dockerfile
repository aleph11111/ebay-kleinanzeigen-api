# Use Playwright's official Python image — ships with matching
# Chromium + all system deps pre-installed, avoiding the
# `playwright install-deps` package-name drift against Ubuntu archives.
FROM mcr.microsoft.com/playwright/python:v1.66.1-noble

WORKDIR /app

COPY requirements.txt .
# pip is not needed at runtime, and its bundled pkg_resources (setuptools 70.3.0) is
# reported as CVE-2025-47273 with no fixed pip release available.
RUN pip install --no-cache-dir -r requirements.txt && pip uninstall -y pip

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
