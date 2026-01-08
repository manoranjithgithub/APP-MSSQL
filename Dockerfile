FROM python:3.11-slim

# Install system deps required by pyodbc / ODBC drivers
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential \
        curl \
        gnupg \
        ca-certificates \
        unixodbc \
        unixodbc-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Microsoft ODBC Driver 18 for SQL Server (official) - use gpg dearmor (apt-key is deprecated)
RUN set -eux; \
    curl -sSL https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor > /etc/apt/trusted.gpg.d/microsoft.gpg; \
    curl -sSL https://packages.microsoft.com/config/debian/12/prod.list > /etc/apt/sources.list.d/mssql-release.list; \
    apt-get update; \
    DEBIAN_FRONTEND=noninteractive ACCEPT_EULA=Y apt-get install -y --no-install-recommends msodbcsql18; \
    rm -rf /var/lib/apt/lists/* /etc/apt/sources.list.d/mssql-release.list

WORKDIR /app
COPY . /app

# Install Python deps (pyodbc requires the system libraries above)
RUN pip install --no-cache-dir -r requirements.txt

# Quick runtime check (safe; will print available ODBC drivers)
RUN python - <<'PY'
import pyodbc
print('pyodbc OK, drivers:', pyodbc.drivers())
PY

ENV PORT=8000
EXPOSE 8000
CMD ["python", "app.py"]
