"""
Capa de persistencia usando sqlite3 (libreria estandar de Python).

La consigna pide explicitamente usar sqlite3, por eso NO usamos un ORM.
Guardamos cada entidad como una fila con una columna 'data' en formato JSON
(comodo para los objetos anidados como category, tags y photoUrls) mas
algunas columnas sueltas (status, name) para poder filtrar con SQL.

La base se crea como archivo 'petstore.db' junto a este modulo (persistente).
Si preferis una base en memoria, cambia DB_PATH por ":memory:".
"""
import json
import sqlite3
from pathlib import Path

DB_PATH = str(Path(__file__).parent / "petstore.db")


def get_connection() -> sqlite3.Connection:
    """Devuelve una conexion nueva. row_factory=Row permite acceder por nombre."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Crea las tablas si no existen y carga datos de ejemplo la primera vez."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS pets (
            id     INTEGER PRIMARY KEY,
            name   TEXT NOT NULL,
            status TEXT,
            data   TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id     INTEGER PRIMARY KEY,
            status TEXT,
            data   TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            id       INTEGER,
            data     TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()
    _seed_if_empty()


def next_id(conn: sqlite3.Connection, table: str) -> int:
    """Calcula el proximo id disponible para una tabla."""
    row = conn.execute(f"SELECT MAX(id) AS m FROM {table}").fetchone()
    return (row["m"] or 0) + 1


def _seed_if_empty() -> None:
    """Carga unos registros de ejemplo solo si las tablas estan vacias."""
    conn = get_connection()
    pets_count = conn.execute("SELECT COUNT(*) AS c FROM pets").fetchone()["c"]
    if pets_count == 0:
        sample_pets = [
            {
                "id": 1, "name": "doggie", "status": "available",
                "category": {"id": 1, "name": "Dogs"},
                "photoUrls": ["https://example.com/dog.png"],
                "tags": [{"id": 1, "name": "friendly"}],
            },
            {
                "id": 2, "name": "kitty", "status": "pending",
                "category": {"id": 2, "name": "Cats"},
                "photoUrls": ["https://example.com/cat.png"],
                "tags": [{"id": 2, "name": "calm"}],
            },
            {
                "id": 3, "name": "parrot", "status": "sold",
                "category": {"id": 3, "name": "Birds"},
                "photoUrls": ["https://example.com/bird.png"],
                "tags": [{"id": 3, "name": "loud"}],
            },
        ]
        for p in sample_pets:
            conn.execute(
                "INSERT INTO pets (id, name, status, data) VALUES (?, ?, ?, ?)",
                (p["id"], p["name"], p["status"], json.dumps(p)),
            )

        sample_orders = [
            {"id": 1, "petId": 1, "quantity": 1, "shipDate": "2024-01-23T04:56:07+00:00",
             "status": "placed", "complete": False},
            {"id": 2, "petId": 2, "quantity": 2, "shipDate": "2024-02-10T10:00:00+00:00",
             "status": "approved", "complete": True},
        ]
        for o in sample_orders:
            conn.execute(
                "INSERT INTO orders (id, status, data) VALUES (?, ?, ?)",
                (o["id"], o["status"], json.dumps(o)),
            )

        sample_users = [
            {"id": 1, "username": "user1", "firstName": "John", "lastName": "Doe",
             "email": "john@example.com", "password": "12345", "phone": "0991234567",
             "userStatus": 1},
        ]
        for u in sample_users:
            conn.execute(
                "INSERT INTO users (username, id, data) VALUES (?, ?, ?)",
                (u["username"], u["id"], json.dumps(u)),
            )
        conn.commit()
    conn.close()
