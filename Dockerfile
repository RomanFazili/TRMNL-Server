# Keep this version equal to the playwright version in requirements.txt.
FROM mcr.microsoft.com/playwright/python:v1.66.1-noble

WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app app

# Lets the server create its database here if there is no volume.
RUN chown pwuser /srv
USER pwuser
# One worker only: the current screen is kept in memory.
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1"]
