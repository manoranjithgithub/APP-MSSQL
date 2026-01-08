Quick notes to fix the libodbc.so.2 ImportError when deploying to Linux containers

Cause
- The error `ImportError: libodbc.so.2: cannot open shared object file: No such file or directory` means the system ODBC library (provided by unixODBC or libodbc1) is not installed in the container runtime.

Fix (recommended)
- Use the included `Dockerfile` which installs `unixodbc` and `unixodbc-dev` before installing Python dependencies.
- (Optional) If you prefer the official Microsoft ODBC driver for SQL Server, uncomment the msodbcsql18 block in the Dockerfile.

Build & run locally
1. docker build -t app-base .
2. docker run -e DB_HOST=<server> -e DB_USER=<user> -e DB_PASSWORD=<pass> -p 8000:8000 app-base

Quick verification inside container
- Check pyodbc import and drivers:
  docker run --rm app-base python -c "import pyodbc; print('drivers:', pyodbc.drivers())"
- Hit health endpoint:
  curl http://localhost:8000/  # should return MSSQL version (if DB envs point to a reachable SQL Server)

Notes for managed platforms
- If you use Nimbuz buildpacks or another managed builder that doesn't let you control system packages, use a custom Docker image (recommended) or add a pre-build hook that installs `unixodbc` / `libodbc1`.

If you want, I can also:
- Add a small `docker-compose.yml` for local testing ✅
- Add CI build step that builds the image and runs the pyodbc check ⚙️
