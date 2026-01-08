Quick notes to fix the libodbc.so.2 ImportError when deploying to Linux containers

Cause
- The error `ImportError: libodbc.so.2: cannot open shared object file: No such file or directory` means the system ODBC library (provided by unixODBC or libodbc1) is not installed in the container runtime.

Fix (recommended)
- Use the included `Dockerfile` which installs `unixodbc`, `unixodbc-dev`, and the Microsoft ODBC driver `msodbcsql18` before installing Python dependencies.

Build & run locally
1. docker build -t app-base .
2. docker run -e DB_HOST=<server> -e DB_USER=<user> -e DB_PASSWORD=<pass> -p 8000:8000 app-base

Quick verification inside container
- Check pyodbc import and drivers:
  docker run --rm app-base python -c "import pyodbc; print('drivers:', pyodbc.drivers())"
- Hit health endpoint:
  curl http://localhost:8000/  # should return MSSQL version (if DB envs point to a reachable SQL Server)

Local integration with Docker Compose
1. Start local SQL Server and app:
   docker compose up --build
2. Wait until the `db` service healthcheck passes, then:
   curl http://localhost:8000/

CI / Automated check
- A GitHub Actions workflow is included at `.github/workflows/ci.yml`. It builds the Docker image and runs a quick pyodbc import/drivers check inside the image to verify the ODBC/native deps are present.

Notes
- The compose file runs SQL Server (image `mcr.microsoft.com/mssql/server:2022-latest`) with `SA_PASSWORD=Test@123`. Modify the password and envs as needed for security in your environment.

Notes for managed platforms
- If you use Nimbuz buildpacks or another managed builder that doesn't let you control system packages, use a custom Docker image (recommended) or add a pre-build hook that installs `unixodbc` / `libodbc1`.

If you want, I can also:
- Add a small `docker-compose.yml` for local testing ✅
- Add CI build step that builds the image and runs the pyodbc check ⚙️
