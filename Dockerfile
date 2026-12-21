FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Create a non-root user (fixed UID for K8s securityContext compatibility)
RUN useradd --create-home --uid 10001 appuser

# Copy only runtime files
COPY --chown=appuser:appuser simple_app.py .
COPY --chown=appuser:appuser templates/ ./templates/

USER appuser

EXPOSE 5000

# Start Flask application with Gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "simple_app:app"]
