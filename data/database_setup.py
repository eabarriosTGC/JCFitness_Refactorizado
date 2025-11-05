# --- START OF FILE data/database_setup.py ---
import sqlite3
import os
import sys

# Añade la raíz del proyecto al path para que las importaciones funcionen
try: base_path = sys._MEIPASS
except AttributeError: base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, base_path)

from data.database import get_persistent_db_path

def setup_database():
    """Crea (o recrea) todas las tablas necesarias para la aplicación."""
    print("--- [SETUP SCRIPT] Iniciando la configuración de la base de datos... ---")
    
    db_path = get_persistent_db_path()
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        print(f"--- [SETUP SCRIPT] Conectado a {db_path}. Creando tablas... ---")

        cursor.executescript("""
            DROP TABLE IF EXISTS Gastos; DROP TABLE IF EXISTS PagosDiariosEntrenadores; DROP TABLE IF EXISTS Entrenadores;
            DROP TABLE IF EXISTS PagosMensualidades; DROP TABLE IF EXISTS Asistencias; DROP TABLE IF EXISTS Miembros;
        """)

        cursor.executescript("""
            CREATE TABLE Miembros (
                id_miembro INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL, apellido TEXT, sexo TEXT, fecha_registro DATE NOT NULL
            );
            CREATE TABLE Asistencias (
                id_asistencia INTEGER PRIMARY KEY AUTOINCREMENT, id_miembro INTEGER NOT NULL, fecha DATE NOT NULL,
                hora_entrada TIME, hora_salida TIME, FOREIGN KEY (id_miembro) REFERENCES Miembros(id_miembro) ON DELETE CASCADE
            );
            CREATE TABLE PagosMensualidades (
                id_pago INTEGER PRIMARY KEY AUTOINCREMENT, id_miembro INTEGER NOT NULL, fecha_pago TIMESTAMP NOT NULL,
                monto REAL NOT NULL, FOREIGN KEY (id_miembro) REFERENCES Miembros(id_miembro) ON DELETE CASCADE
            );
            CREATE TABLE Entrenadores ( id_entrenador INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL, apellido TEXT );
            CREATE TABLE PagosDiariosEntrenadores (
                id_pago INTEGER PRIMARY KEY AUTOINCREMENT, id_entrenador INTEGER NOT NULL, fecha_pago TIMESTAMP NOT NULL,
                monto REAL NOT NULL CHECK(monto > 0), FOREIGN KEY (id_entrenador) REFERENCES Entrenadores(id_entrenador) ON DELETE CASCADE
            );
            CREATE TABLE Gastos (
                id_gasto INTEGER PRIMARY KEY AUTOINCREMENT, fecha TIMESTAMP NOT NULL, gasto_admin REAL DEFAULT 0,
                gasto_aseo REAL DEFAULT 0, total_entrenadores REAL DEFAULT 0, gasto_otros REAL DEFAULT 0,
                descripcion_otros TEXT
            );
        """)
        
        conn.commit()
        conn.close()
        
        print(f"--- [SETUP SCRIPT] ¡Todas las tablas han sido creadas exitosamente en: {db_path}! ---")

    except sqlite3.Error as e:
        print(f"--- [SETUP SCRIPT] ¡ERROR! No se pudieron crear las tablas: {e} ---")

if __name__ == "__main__":
    setup_database()