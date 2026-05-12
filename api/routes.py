"""
API REST – Rutas del Web Service
Prefijo: /api
"""

from flask import Blueprint, jsonify, request
from database import get_connection
from structures import pila_ventas, tabla_productos
from datetime import date, timedelta

api_bp = Blueprint("api", __name__)


# ═══════════════════════════════════════════════
#  UTILIDADES
# ═══════════════════════════════════════════════
def _row_to_dict(cursor, row):
    cols = [d[0] for d in cursor.description]
    return dict(zip(cols, row))


def _serialize(obj):
    """Convierte tipos no-serializables para JSON."""
    if isinstance(obj, (date,)):
        return obj.isoformat()
    return str(obj)


def _json(data, status=200):
    return jsonify(data), status


# ═══════════════════════════════════════════════
#  VENTAS
# ═══════════════════════════════════════════════

@api_bp.route("/ventas", methods=["GET"])
def get_ventas():
    """
    GET /api/ventas
    Parámetros opcionales: fecha_inicio, fecha_fin, limite
    """
    fecha_inicio = request.args.get("fecha_inicio", str(date.today() - timedelta(days=29)))
    fecha_fin    = request.args.get("fecha_fin",    str(date.today()))
    limite       = int(request.args.get("limite", 100))

    conn = get_connection()
    if not conn:
        return _json({"error": "No se pudo conectar a la base de datos"}, 500)

    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT v.id, p.codigo, p.nombre, p.categoria,
                   v.cantidad, v.precio_unitario, v.total,
                   v.vendedor, v.fecha_venta, v.hora_venta
            FROM ventas v
            JOIN productos p ON v.producto_id = p.id
            WHERE v.fecha_venta BETWEEN %s AND %s
            ORDER BY v.fecha_venta DESC, v.hora_venta DESC
            LIMIT %s
        """, (fecha_inicio, fecha_fin, limite))

        rows = cursor.fetchall()
        ventas = []
        for row in rows:
            d = _row_to_dict(cursor, row)
            d["fecha_venta"] = _serialize(d["fecha_venta"])
            d["hora_venta"]  = str(d["hora_venta"])
            ventas.append(d)

        # Cargar las más recientes en la pila
        pila_ventas.cargar_desde_lista(ventas[:20])

        cursor.close()
        conn.close()
        return _json({"ventas": ventas, "total": len(ventas)})
    except Exception as e:
        return _json({"error": str(e)}, 500)


@api_bp.route("/ventas/recientes", methods=["GET"])
def get_ventas_recientes():
    """
    GET /api/ventas/recientes
    Retorna las ventas almacenadas en la pila (máx. 20).
    Si la pila está vacía, la carga primero desde BD.
    """
    if pila_ventas.esta_vacia():
        # Disparar la carga desde BD
        get_ventas()

    return _json({
        "ventas":  pila_ventas.to_list(),
        "total":   pila_ventas.tamano(),
        "fuente":  "pila_lifo",
        "peek":    pila_ventas.peek(),
    })


@api_bp.route("/ventas", methods=["POST"])
def crear_venta():
    """
    POST /api/ventas
    Body JSON: { producto_codigo, cantidad, vendedor }
    """
    data = request.get_json(silent=True) or {}
    codigo   = data.get("producto_codigo", "").strip().upper()
    cantidad = int(data.get("cantidad", 1))
    vendedor = data.get("vendedor", "").strip()

    if not all([codigo, cantidad > 0, vendedor]):
        return _json({"error": "Campos requeridos: producto_codigo, cantidad, vendedor"}, 400)

    # Buscar producto en tabla hash (O(1))
    producto = tabla_productos.buscar(codigo)
    if not producto:
        # Intentar desde BD si la hash no tiene datos
        conn = get_connection()
        if not conn:
            return _json({"error": "Conexión fallida"}, 500)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM productos WHERE codigo=%s AND activo=1", (codigo,))
        row = cursor.fetchone()
        if not row:
            cursor.close(); conn.close()
            return _json({"error": f"Producto '{codigo}' no encontrado o inactivo"}, 404)
        producto = _row_to_dict(cursor, row)
        tabla_productos.insertar(codigo, producto)
        cursor.close()
        conn.close()

    precio_unit = float(producto["precio"])
    total       = round(precio_unit * cantidad, 2)
    hoy         = date.today()

    conn = get_connection()
    if not conn:
        return _json({"error": "Conexión fallida"}, 500)
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO ventas (producto_id, cantidad, precio_unitario, total, vendedor, fecha_venta, hora_venta)
            VALUES (%s, %s, %s, %s, %s, %s, NOW())
        """, (producto["id"], cantidad, precio_unit, total, vendedor, hoy))
        conn.commit()
        venta_id = cursor.lastrowid

        nueva_venta = {
            "id":             venta_id,
            "codigo":         codigo,
            "nombre":         producto["nombre"],
            "categoria":      producto["categoria"],
            "cantidad":       cantidad,
            "precio_unitario": precio_unit,
            "total":          total,
            "vendedor":       vendedor,
            "fecha_venta":    str(hoy),
        }
        pila_ventas.push(nueva_venta)

        cursor.close(); conn.close()
        return _json({"mensaje": "Venta registrada exitosamente", "venta": nueva_venta}, 201)
    except Exception as e:
        return _json({"error": str(e)}, 500)


# ═══════════════════════════════════════════════
#  PRODUCTOS
# ═══════════════════════════════════════════════

@api_bp.route("/productos", methods=["GET"])
def get_productos():
    """GET /api/productos — Retorna todos los productos activos."""
    # Si la tabla hash ya tiene datos, usarlos directamente
    if tabla_productos.total() > 0:
        return _json({"productos": tabla_productos.todos(), "fuente": "hash_table", "total": tabla_productos.total()})

    conn = get_connection()
    if not conn:
        return _json({"error": "Conexión fallida"}, 500)
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM productos WHERE activo=1 ORDER BY categoria, nombre")
        rows = cursor.fetchall()
        productos = [_row_to_dict(cursor, r) for r in rows]
        for p in productos:
            p["creado_en"] = _serialize(p.get("creado_en", ""))
        tabla_productos.cargar_desde_lista(productos)
        cursor.close(); conn.close()
        return _json({"productos": productos, "fuente": "mysql", "total": len(productos)})
    except Exception as e:
        return _json({"error": str(e)}, 500)


@api_bp.route("/productos/<string:codigo>", methods=["GET"])
def get_producto(codigo):
    """GET /api/productos/<codigo> — Búsqueda O(1) por tabla hash."""
    producto = tabla_productos.buscar(codigo)
    if producto:
        return _json({"producto": producto, "fuente": "hash_table"})

    conn = get_connection()
    if not conn:
        return _json({"error": "Conexión fallida"}, 500)
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM productos WHERE codigo=%s AND activo=1", (codigo.upper(),))
        row = cursor.fetchone()
        if not row:
            return _json({"error": "Producto no encontrado"}, 404)
        producto = _row_to_dict(cursor, row)
        producto["creado_en"] = _serialize(producto.get("creado_en", ""))
        tabla_productos.insertar(codigo, producto)
        cursor.close(); conn.close()
        return _json({"producto": producto, "fuente": "mysql"})
    except Exception as e:
        return _json({"error": str(e)}, 500)


@api_bp.route("/productos", methods=["POST"])
def crear_producto():
    """POST /api/productos"""
    data = request.get_json(silent=True) or {}
    campos = ["codigo", "nombre", "categoria", "precio", "stock"]
    for c in campos:
        if not data.get(c):
            return _json({"error": f"Campo requerido: {c}"}, 400)

    conn = get_connection()
    if not conn:
        return _json({"error": "Conexión fallida"}, 500)
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO productos (codigo, nombre, categoria, precio, stock)
            VALUES (%s, %s, %s, %s, %s)
        """, (data["codigo"].upper(), data["nombre"], data["categoria"],
              float(data["precio"]), int(data["stock"])))
        conn.commit()
        data["id"] = cursor.lastrowid
        data["codigo"] = data["codigo"].upper()
        tabla_productos.insertar(data["codigo"], data)
        cursor.close(); conn.close()
        return _json({"mensaje": "Producto creado", "producto": data}, 201)
    except Exception as e:
        return _json({"error": str(e)}, 500)


# ═══════════════════════════════════════════════
#  ANÁLISIS / DASHBOARD
# ═══════════════════════════════════════════════

@api_bp.route("/analisis/resumen", methods=["GET"])
def resumen():
    """GET /api/analisis/resumen — KPIs para el dashboard."""
    conn = get_connection()
    if not conn:
        return _json({"error": "Conexión fallida"}, 500)
    try:
        cursor = conn.cursor()
        hoy = str(date.today())

        cursor.execute("SELECT COUNT(*), COALESCE(SUM(total),0) FROM ventas WHERE fecha_venta=%s", (hoy,))
        cnt_hoy, total_hoy = cursor.fetchone()

        ayer = str(date.today() - timedelta(days=1))
        cursor.execute("SELECT COUNT(*), COALESCE(SUM(total),0) FROM ventas WHERE fecha_venta=%s", (ayer,))
        cnt_ayer, total_ayer = cursor.fetchone()

        cursor.execute("SELECT COUNT(*), COALESCE(SUM(total),0) FROM ventas WHERE MONTH(fecha_venta)=MONTH(CURDATE()) AND YEAR(fecha_venta)=YEAR(CURDATE())")
        cnt_mes, total_mes = cursor.fetchone()

        cursor.execute("SELECT COUNT(*) FROM productos WHERE activo=1")
        total_prods = cursor.fetchone()[0]

        cursor.close(); conn.close()
        return _json({
            "ventas_hoy":    int(cnt_hoy),
            "ingresos_hoy":  float(total_hoy),
            "ventas_ayer":   int(cnt_ayer),
            "ingresos_ayer": float(total_ayer),
            "ventas_mes":    int(cnt_mes),
            "ingresos_mes":  float(total_mes),
            "total_productos": int(total_prods),
            "pila_tamano":   pila_ventas.tamano(),
            "hash_tamano":   tabla_productos.total(),
        })
    except Exception as e:
        return _json({"error": str(e)}, 500)


@api_bp.route("/analisis/diario", methods=["GET"])
def ventas_diarias():
    """GET /api/analisis/diario?dias=30 — Ventas agrupadas por día."""
    dias = int(request.args.get("dias", 30))
    conn = get_connection()
    if not conn:
        return _json({"error": "Conexión fallida"}, 500)
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT fecha_venta, COUNT(*) AS transacciones, SUM(total) AS ingresos
            FROM ventas
            WHERE fecha_venta >= CURDATE() - INTERVAL %s DAY
            GROUP BY fecha_venta
            ORDER BY fecha_venta ASC
        """, (dias,))
        rows = cursor.fetchall()
        data = [{"fecha": str(r[0]), "transacciones": int(r[1]), "ingresos": float(r[2])} for r in rows]
        cursor.close(); conn.close()
        return _json({"datos": data})
    except Exception as e:
        return _json({"error": str(e)}, 500)


@api_bp.route("/analisis/top-productos", methods=["GET"])
def top_productos():
    """GET /api/analisis/top-productos?limite=5"""
    limite = int(request.args.get("limite", 5))
    conn = get_connection()
    if not conn:
        return _json({"error": "Conexión fallida"}, 500)
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.nombre, p.categoria, p.codigo,
                   SUM(v.cantidad) AS unidades_vendidas,
                   SUM(v.total)    AS ingresos_totales
            FROM ventas v
            JOIN productos p ON v.producto_id = p.id
            WHERE v.fecha_venta >= CURDATE() - INTERVAL 30 DAY
            GROUP BY p.id
            ORDER BY ingresos_totales DESC
            LIMIT %s
        """, (limite,))
        rows = cursor.fetchall()
        data = [{"nombre": r[0], "categoria": r[1], "codigo": r[2],
                 "unidades": int(r[3]), "ingresos": float(r[4])} for r in rows]
        cursor.close(); conn.close()
        return _json({"productos": data})
    except Exception as e:
        return _json({"error": str(e)}, 500)


@api_bp.route("/analisis/por-categoria", methods=["GET"])
def por_categoria():
    """GET /api/analisis/por-categoria"""
    conn = get_connection()
    if not conn:
        return _json({"error": "Conexión fallida"}, 500)
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.categoria, SUM(v.total) AS ingresos, COUNT(v.id) AS transacciones
            FROM ventas v
            JOIN productos p ON v.producto_id = p.id
            WHERE v.fecha_venta >= CURDATE() - INTERVAL 30 DAY
            GROUP BY p.categoria
            ORDER BY ingresos DESC
        """)
        rows = cursor.fetchall()
        data = [{"categoria": r[0], "ingresos": float(r[1]), "transacciones": int(r[2])} for r in rows]
        cursor.close(); conn.close()
        return _json({"categorias": data})
    except Exception as e:
        return _json({"error": str(e)}, 500)


@api_bp.route("/estructuras/estado", methods=["GET"])
def estado_estructuras():
    """GET /api/estructuras/estado — Diagnóstico de las estructuras en memoria."""
    return _json({
        "pila": {
            "tipo":      "Stack (LIFO)",
            "tamano":    pila_ventas.tamano(),
            "capacidad": 20,
            "peek":      pila_ventas.peek(),
        },
        "tabla_hash": {
            "tipo":      "Hash Table (encadenamiento)",
            "total":     tabla_productos.total(),
            "capacidad": 64,
        },
    })
