-- ════════════════════════════════════════════════════════
--  VentasSys — Script de inicialización MySQL
--  Ejecutar con: mysql -u root -p < db_setup.sql
-- ════════════════════════════════════════════════════════

CREATE DATABASE IF NOT EXISTS ventas_db
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE ventas_db;

-- ── Tabla: productos ──────────────────────────────────────
CREATE TABLE IF NOT EXISTS productos (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    codigo      VARCHAR(20)   NOT NULL UNIQUE,
    nombre      VARCHAR(100)  NOT NULL,
    categoria   VARCHAR(50)   NOT NULL,
    precio      DECIMAL(10,2) NOT NULL,
    stock       INT           NOT NULL DEFAULT 0,
    activo      TINYINT(1)    NOT NULL DEFAULT 1,
    creado_en   TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ── Tabla: ventas ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS ventas (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    producto_id     INT           NOT NULL,
    cantidad        INT           NOT NULL,
    precio_unitario DECIMAL(10,2) NOT NULL,
    total           DECIMAL(10,2) NOT NULL,
    vendedor        VARCHAR(80)   NOT NULL,
    fecha_venta     DATE          NOT NULL,
    hora_venta      TIME          NOT NULL,
    creado_en       TIMESTAMP     DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (producto_id) REFERENCES productos(id)
) ENGINE=InnoDB;

-- ── Datos de muestra: productos ──────────────────────────
INSERT IGNORE INTO productos (codigo, nombre, categoria, precio, stock) VALUES
  ('ELEC-001', 'Laptop HP Pavilion',            'Electrónica',  5499.99, 15),
  ('ELEC-002', 'Monitor LG 24 pulgadas',        'Electrónica',  1899.50, 30),
  ('ELEC-003', 'Teclado Mecánico Redragon',     'Periféricos',   349.00, 50),
  ('ELEC-004', 'Mouse Logitech MX Master',      'Periféricos',   599.00, 45),
  ('ELEC-005', 'Auriculares Sony WH-1000XM5',   'Audio',        2199.00, 20),
  ('HOGAR-001','Cafetera Oster',                'Hogar',         450.00, 25),
  ('HOGAR-002','Licuadora Oster 3 velocidades', 'Hogar',         380.00, 35),
  ('ROPA-001', 'Camisa formal manga larga',     'Ropa',          189.00,100),
  ('ROPA-002', 'Pantalón casual slim fit',      'Ropa',          229.00, 80),
  ('DEPO-001', 'Zapatillas Nike Air Max',       'Deportes',      899.00, 60);

-- ── Datos de muestra: ventas (últimos 30 días) ───────────
INSERT INTO ventas (producto_id, cantidad, precio_unitario, total, vendedor, fecha_venta, hora_venta) VALUES
  (1, 2, 5499.99, 10999.98, 'Carlos Pérez',    CURDATE() - INTERVAL 0 DAY, '09:15:00'),
  (3, 5,  349.00,  1745.00, 'María López',     CURDATE() - INTERVAL 0 DAY, '10:30:00'),
  (2, 1, 1899.50,  1899.50, 'Juan García',     CURDATE() - INTERVAL 1 DAY, '11:45:00'),
  (5, 2, 2199.00,  4398.00, 'Ana Martínez',    CURDATE() - INTERVAL 1 DAY, '14:00:00'),
  (4, 3,  599.00,  1797.00, 'Luis Rodríguez',  CURDATE() - INTERVAL 2 DAY, '08:30:00'),
  (6, 4,  450.00,  1800.00, 'Carlos Pérez',    CURDATE() - INTERVAL 2 DAY, '16:20:00'),
  (7, 2,  380.00,   760.00, 'María López',     CURDATE() - INTERVAL 3 DAY, '09:00:00'),
  (8, 10, 189.00,  1890.00, 'Juan García',     CURDATE() - INTERVAL 3 DAY, '12:10:00'),
  (9, 5,  229.00,  1145.00, 'Ana Martínez',    CURDATE() - INTERVAL 4 DAY, '13:30:00'),
  (10,3,  899.00,  2697.00, 'Luis Rodríguez',  CURDATE() - INTERVAL 4 DAY, '17:45:00'),
  (1, 1, 5499.99,  5499.99, 'Carlos Pérez',    CURDATE() - INTERVAL 5 DAY, '10:00:00'),
  (2, 2, 1899.50,  3799.00, 'María López',     CURDATE() - INTERVAL 6 DAY, '11:15:00'),
  (3, 4,  349.00,  1396.00, 'Juan García',     CURDATE() - INTERVAL 7 DAY, '09:45:00'),
  (4, 1,  599.00,   599.00, 'Ana Martínez',    CURDATE() - INTERVAL 8 DAY, '14:30:00'),
  (5, 3, 2199.00,  6597.00, 'Luis Rodríguez',  CURDATE() - INTERVAL 9 DAY, '08:00:00'),
  (6, 2,  450.00,   900.00, 'Carlos Pérez',    CURDATE() - INTERVAL 10 DAY,'15:00:00'),
  (7, 1,  380.00,   380.00, 'María López',     CURDATE() - INTERVAL 12 DAY,'10:30:00'),
  (8, 6,  189.00,  1134.00, 'Juan García',     CURDATE() - INTERVAL 14 DAY,'13:00:00'),
  (9, 3,  229.00,   687.00, 'Ana Martínez',    CURDATE() - INTERVAL 16 DAY,'16:45:00'),
  (10,2,  899.00,  1798.00, 'Luis Rodríguez',  CURDATE() - INTERVAL 18 DAY,'09:30:00');
