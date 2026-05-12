import os
import mysql.connector
from mysql.connector import Error

# =====================================================
# CONFIGURACIÓN DE BASE DE DATOS
# Railway inyecta estas variables automáticamente.
# Para desarrollo local, crea un archivo .env o
# configura las variables manualmente.
# =====================================================
DB_CONFIG = {
    "host":     os.environ.get("MYSQLHOST",     "localhost"),
    "port":     int(os.environ.get("MYSQLPORT", 3306)),
    "user":     os.environ.get("MYSQLUSER",     "root"),
    "password": os.environ.get("MYSQLPASSWORD", "tu_password"),
    "database": os.environ.get("MYSQLDATABASE", "ventas_db"),
}


def get_connection():
    """Retorna una conexión activa a MySQL."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"[DB ERROR] {e}")
        return None


def init_db():
    """
    Crea la base de datos y tablas si no existen.
    Se ejecuta automáticamente al iniciar la aplicación.
    """
    config_sin_db = {k: v for k, v in DB_CONFIG.items() if k != "database"}
    try:
        conn = mysql.connector.connect(**config_sin_db)
        cursor = conn.cursor()

        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        cursor.execute(f"USE {DB_CONFIG['database']}")

        # Tabla de productos
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS productos (
                id          INT AUTO_INCREMENT PRIMARY KEY,
                codigo      VARCHAR(20)  NOT NULL UNIQUE,
                nombre      VARCHAR(100) NOT NULL,
                categoria   VARCHAR(50)  NOT NULL,
                precio      DECIMAL(10,2) NOT NULL,
                stock       INT          NOT NULL DEFAULT 0,
                activo      TINYINT(1)   NOT NULL DEFAULT 1,
                creado_en   TIMESTAMP    DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Tabla de ventas
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ventas (
                id             INT AUTO_INCREMENT PRIMARY KEY,
                producto_id    INT          NOT NULL,
                cantidad       INT          NOT NULL,
                precio_unitario DECIMAL(10,2) NOT NULL,
                total          DECIMAL(10,2) NOT NULL,
                vendedor       VARCHAR(80)  NOT NULL,
                fecha_venta    DATE         NOT NULL,
                hora_venta     TIME         NOT NULL,
                creado_en      TIMESTAMP    DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (producto_id) REFERENCES productos(id)
            )
        """)

        conn.commit()

        # Insertar datos de muestra si las tablas están vacías
        cursor.execute("SELECT COUNT(*) FROM productos")
        if cursor.fetchone()[0] == 0:
            _insertar_datos_muestra(cursor)
            conn.commit()
            print("[DB] Datos de muestra insertados.")

        cursor.close()
        conn.close()
        print("[DB] Base de datos inicializada correctamente.")

    except Error as e:
        print(f"[DB ERROR] Al inicializar: {e}")


def _insertar_datos_muestra(cursor):
    productos = [
        ("ELEC-001", "Laptop HP Pavilion",            "Electrónica",  5499.99, 15),
        ("ELEC-002", "Monitor LG 24 pulgadas",        "Electrónica",  1899.50, 30),
        ("ELEC-003", "Teclado Mecánico Redragon",     "Periféricos",   349.00, 50),
        ("ELEC-004", "Mouse Logitech MX Master",      "Periféricos",   599.00, 45),
        ("ELEC-005", "Auriculares Sony WH-1000XM5",   "Audio",        2199.00, 20),
        ("HOGAR-001", "Cafetera Oster",               "Hogar",         450.00, 25),
        ("HOGAR-002", "Licuadora Oster 3 velocidades","Hogar",         380.00, 35),
        ("ROPA-001",  "Camisa formal manga larga",    "Ropa",          189.00, 100),
        ("ROPA-002",  "Pantalón casual slim fit",     "Ropa",          229.00, 80),
        ("DEPO-001",  "Zapatillas Nike Air Max",      "Deportes",      899.00, 60),
    ]

    cursor.executemany(
        "INSERT INTO productos (codigo, nombre, categoria, precio, stock) VALUES (%s,%s,%s,%s,%s)",
        productos,
    )

    import random
    from datetime import date, timedelta, time as dtime

    vendedores = ["Carlos Pérez", "María López", "Juan García", "Ana Martínez", "Luis Rodríguez"]
    hoy = date.today()

    ventas = []
    for _ in range(60):
        prod_id  = random.randint(1, 10)
        cantidad = random.randint(1, 5)
        precio   = round(random.uniform(200, 5500), 2)
        total    = round(precio * cantidad, 2)
        vendedor = random.choice(vendedores)
        fecha    = hoy - timedelta(days=random.randint(0, 29))
        hora     = dtime(random.randint(8, 20), random.randint(0, 59))
        ventas.append((prod_id, cantidad, precio, total, vendedor, fecha, hora))

    cursor.executemany(
        """INSERT INTO ventas
           (producto_id, cantidad, precio_unitario, total, vendedor, fecha_venta, hora_venta)
           VALUES (%s,%s,%s,%s,%s,%s,%s)""",
        ventas,
    )
