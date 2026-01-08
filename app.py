from flask import Flask, request, jsonify
import pyodbc
import os

app = Flask(__name__)

def get_connection():
    server = os.environ.get("DB_HOST")
    database = os.environ.get("DB_NAME", "master")
    user = os.environ.get("DB_USER")
    password = os.environ.get("DB_PASSWORD")
    port = os.environ.get("DB_PORT", "1433")
    # validate required env vars early for clearer errors
    if not server or not user or not password:
        raise RuntimeError("Missing required DB env vars: DB_HOST, DB_USER, DB_PASSWORD")

    # Detect available ODBC drivers and pick a suitable SQL Server driver
    available_drivers = pyodbc.drivers()
    print("Available ODBC drivers:", available_drivers)
    preferred = [
        "ODBC Driver 18 for SQL Server",
        "ODBC Driver 17 for SQL Server",
        "ODBC Driver 13 for SQL Server",
        "ODBC Driver 11 for SQL Server",
        "SQL Server",
        "FreeTDS"
    ]
    driver = None
    for d in preferred:
        if d in available_drivers:
            driver = d
            break

    if not driver:
        if available_drivers:
            raise RuntimeError(
                "No suitable ODBC driver found. Available drivers: {}. "
                "Install 'msodbcsql18' (Microsoft ODBC driver) or ensure unixODBC and a compatible driver are installed.".format(available_drivers)
            )
        else:
            raise RuntimeError(
                "No ODBC drivers detected (pyodbc found but no drivers). "
                "Install unixODBC and a SQL Server ODBC driver (msodbcsql18) in your image."
            )

    conn_str = (
        f"DRIVER={{{driver}}};"
        f"SERVER={server},{port};"
        f"DATABASE={database};"
        f"UID={user};"
        f"PWD={password};"
        "Encrypt=no;TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str, autocommit=False)

# -------------------------
# TEST CONNECTION
# -------------------------
@app.route("/")
def test_db():
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT @@VERSION")
        version = cur.fetchone()[0]
        cur.close()
        conn.close()
        return f"✅ MSSQL Connected Successfully<br>{version}"
    except Exception as e:
        return f"❌ Database connection failed:<br>{str(e)}"


# -------------------------
# CREATE TABLE (ONE TIME)
# -------------------------
@app.route("/init")
def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'users')
        BEGIN
            CREATE TABLE users (
                id INT IDENTITY(1,1) PRIMARY KEY,
                name NVARCHAR(255) NOT NULL,
                email NVARCHAR(255) NOT NULL
            );
        END
    """)
    conn.commit()
    cur.close()
    conn.close()
    return "✅ Table created successfully"


# -------------------------
# CREATE USER
# -------------------------
@app.route("/users", methods=["POST"])
def create_user():
    data = request.json
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (name, email) VALUES (?, ?); SELECT SCOPE_IDENTITY();",
        (data["name"], data["email"])
    )
    user_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"id": int(user_id), "message": "User created"}), 201


# -------------------------
# READ USERS
# -------------------------
@app.route("/users", methods=["GET"])
def get_users():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name, email FROM users")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    users = [{"id": r[0], "name": r[1], "email": r[2]} for r in rows]
    return jsonify(users)


# -------------------------
# UPDATE USER
# -------------------------
@app.route("/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    data = request.json
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET name=?, email=? WHERE id=?",
        (data["name"], data["email"], user_id)
    )
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"message": "User updated"})


# -------------------------
# DELETE USER
# -------------------------
@app.route("/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE id=?", (user_id,))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"message": "User deleted"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
