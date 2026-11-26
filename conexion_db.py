import os
from datetime import datetime
import mysql.connector

# Clave maestra para operaciones administrativas (configurable por variable de entorno)
CLAVE_ADMIN = os.environ.get("ADMIN_KEY", "1234")


def conectar_db():
    """Establece y retorna una nueva conexión con la base de datos MySQL."""
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", "1234"),
        database=os.environ.get("DB_NAME", "base_datos"),
        charset="utf8mb4",
    )


def registrar_log(accion, usuario="invitado", nombre="Sistema", apellido="Invitado"):
    """Registra las acciones de los usuarios en el archivo local 'sistema.log' y en la base de datos MySQL."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    usuario_log = usuario if usuario else "invitado"
    nombre_log = nombre if nombre else "Sistema"
    apellido_log = apellido if apellido else "Invitado"

    log_entry = f"[{timestamp}] - Usuario: [{usuario_log} {nombre_log} {apellido_log}] - Acción: {accion}\n"

    # Registro en archivo de texto local
    try:
        with open("sistema.log", "a", encoding="utf-8") as f:
            f.write(log_entry)
    except Exception as e:
        print(f"Error al escribir en el log local: {e}")

    # Registro en la base de datos
    conexion = None
    try:
        conexion = conectar_db()
        cursor = conexion.cursor()
        sql = "INSERT INTO historial_cambios (fecha_hora, nombre, apellido, usuario, accion) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(sql, (timestamp, nombre_log, apellido_log, usuario_log, accion))
        conexion.commit()
    except Exception as e:
        print(f"Error al guardar historial en BD: {e}")
    finally:
        if conexion is not None:
            try:
                conexion.close()
            except Exception:
                pass


def inicializar_sistema_usuarios():
    """Verifica y asegura la estructura de tablas, columnas de borrado lógico y el usuario administrador."""
    conexion = None
    try:
        conexion = conectar_db()
        cursor = conexion.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(45),
                apellido VARCHAR(45),
                usuario VARCHAR(45) UNIQUE,
                contrasena VARCHAR(45)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS historial_cambios (
                id INT AUTO_INCREMENT PRIMARY KEY,
                fecha_hora VARCHAR(30),
                nombre VARCHAR(45),
                apellido VARCHAR(45),
                usuario VARCHAR(45),
                accion TEXT
            )
        """)

        cursor.execute("SHOW COLUMNS FROM historial_cambios LIKE 'nombre'")
        if not cursor.fetchone():
            cursor.execute(
                "ALTER TABLE historial_cambios ADD COLUMN nombre VARCHAR(45) AFTER fecha_hora"
            )
            cursor.execute(
                "ALTER TABLE historial_cambios ADD COLUMN apellido VARCHAR(45) AFTER nombre"
            )
            conexion.commit()

        try:
            cursor.execute("SHOW TABLES LIKE 'proveedores'")
            if cursor.fetchone():
                cursor.execute("SHOW COLUMNS FROM proveedores LIKE 'marca'")
                if not cursor.fetchone():
                    cursor.execute("ALTER TABLE proveedores ADD COLUMN marca VARCHAR(100)")
                    conexion.commit()

                cursor.execute("SHOW COLUMNS FROM proveedores LIKE 'rif'")
                if not cursor.fetchone():
                    cursor.execute("ALTER TABLE proveedores ADD COLUMN rif VARCHAR(45)")
                    conexion.commit()
        except Exception as e_prov:
            print(f"Aviso en verificación de columnas proveedores: {e_prov}")

        try:
            cursor.execute("SHOW TABLES LIKE 'modelos'")
            if cursor.fetchone():
                cursor.execute("SHOW COLUMNS FROM modelos")
                cols_mod = {str(row[0]).lower() for row in cursor.fetchall()}

                if "estado" in cols_mod and "estado_de_almacen" not in cols_mod:
                    cursor.execute(
                        "ALTER TABLE modelos CHANGE COLUMN estado estado_de_almacen VARCHAR(45)"
                    )
                    conexion.commit()
                    cols_mod.discard("estado")
                    cols_mod.add("estado_de_almacen")

                columnas_nuevas = {
                    "estado_de_almacen": "VARCHAR(45)",
                    "nota_dano": "TEXT",
                    "nota_disponible": "TEXT",
                    "nota_asignado": "TEXT",
                    "lote": "VARCHAR(100)",
                    "eliminado": "TINYINT(1) DEFAULT 0",
                    "motivo_eliminacion": "TEXT",
                }
                for col_nueva, tipo in columnas_nuevas.items():
                    if col_nueva not in cols_mod:
                        cursor.execute(f"ALTER TABLE modelos ADD COLUMN `{col_nueva}` {tipo}")
                        conexion.commit()
        except Exception as e_mod:
            print(f"Aviso en verificación de columnas modelos: {e_mod}")

        cursor.execute("SELECT COUNT(*) FROM usuarios WHERE usuario = 'faroca'")
        if cursor.fetchone()[0] == 0:
            cursor.execute(
                "INSERT INTO usuarios (nombre, apellido, usuario, contrasena) VALUES ('Administrador', 'Sistema', 'faroca', '1234')"
            )
            conexion.commit()
    except Exception as e:
        print(f"Error al inicializar las tablas del sistema: {e}")
    finally:
        if conexion is not None:
            try:
                conexion.close()
            except Exception:
                pass
