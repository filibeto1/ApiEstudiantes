import sqlite3
from contextlib import contextmanager

DB_PATH = "estudiantes.db"

@contextmanager
def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def init_db():
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS estudiantes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                edad INTEGER NOT NULL,
                carrera TEXT,
                promedio REAL,
                fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        cursor.execute("SELECT COUNT(*) FROM estudiantes")
        if cursor.fetchone()[0] == 0:
            cursor.executemany('''
                INSERT INTO estudiantes (nombre, edad, carrera, promedio)
                VALUES (?, ?, ?, ?)
            ''', [
                ('Ana García', 20, 'Ingeniería en Sistemas', 88.5),
                ('Carlos Mendoza', 22, 'Medicina', 92.3),
                ('María López', 19, 'Arquitectura', 85.7)
            ])
        print("Base de datos SQLite inicializada correctamente")

init_db()