"""
Estructuras de datos personalizadas:
  - Pila (Stack)       → almacena ventas recientes (LIFO)
  - Tabla Hash         → consultas rápidas de productos por código
"""


# ─────────────────────────────────────────────
#  PILA  (Stack) – Ventas Recientes
# ─────────────────────────────────────────────
class PilaVentas:
    """
    Pila LIFO para almacenar las ventas más recientes.
    La última venta ingresada es la primera en consultarse.
    """

    def __init__(self, capacidad: int = 20):
        self._datos: list = []
        self._capacidad: int = capacidad

    # ── Operaciones básicas ──────────────────
    def push(self, venta: dict) -> None:
        """Agrega una venta a la cima de la pila."""
        if len(self._datos) >= self._capacidad:
            self._datos.pop(0)          # Elimina la venta más antigua si está llena
        self._datos.append(venta)

    def pop(self) -> dict | None:
        """Extrae y retorna la venta en la cima (más reciente)."""
        if self.esta_vacia():
            return None
        return self._datos.pop()

    def peek(self) -> dict | None:
        """Consulta la venta en la cima sin extraerla."""
        if self.esta_vacia():
            return None
        return self._datos[-1]

    # ── Utilidades ───────────────────────────
    def esta_vacia(self) -> bool:
        return len(self._datos) == 0

    def tamano(self) -> int:
        return len(self._datos)

    def to_list(self) -> list:
        """Retorna todas las ventas en orden LIFO (más reciente primero)."""
        return list(reversed(self._datos))

    def limpiar(self) -> None:
        self._datos.clear()

    def cargar_desde_lista(self, ventas: list) -> None:
        """Carga una lista de ventas en la pila (reemplaza contenido previo)."""
        self.limpiar()
        for v in ventas:
            self.push(v)

    def __repr__(self):
        return f"PilaVentas(tamaño={self.tamano()}, capacidad={self._capacidad})"


# ─────────────────────────────────────────────
#  TABLA HASH – Productos
# ─────────────────────────────────────────────
class TablaHashProductos:
    """
    Tabla hash para consultas O(1) de productos por código.
    Implementación manual con encadenamiento para resolución de colisiones.
    """

    def __init__(self, capacidad: int = 64):
        self._capacidad: int = capacidad
        self._buckets: list = [[] for _ in range(capacidad)]
        self._total: int = 0

    # ── Función hash ─────────────────────────
    def _hash(self, clave: str) -> int:
        """Polinomial rolling hash sobre los caracteres de la clave."""
        h, base, mod = 0, 31, self._capacidad
        for c in clave.upper():
            h = (h * base + ord(c)) % mod
        return h

    # ── Operaciones básicas ──────────────────
    def insertar(self, codigo: str, producto: dict) -> None:
        """Inserta o actualiza un producto por su código."""
        idx = self._hash(codigo)
        bucket = self._buckets[idx]
        for i, (k, _) in enumerate(bucket):
            if k == codigo.upper():
                bucket[i] = (codigo.upper(), producto)
                return
        bucket.append((codigo.upper(), producto))
        self._total += 1

    def buscar(self, codigo: str) -> dict | None:
        """Retorna el producto o None si no existe."""
        idx = self._hash(codigo)
        for k, v in self._buckets[idx]:
            if k == codigo.upper():
                return v
        return None

    def eliminar(self, codigo: str) -> bool:
        """Elimina un producto. Retorna True si fue encontrado."""
        idx = self._hash(codigo)
        bucket = self._buckets[idx]
        for i, (k, _) in enumerate(bucket):
            if k == codigo.upper():
                bucket.pop(i)
                self._total -= 1
                return True
        return False

    # ── Utilidades ───────────────────────────
    def todos(self) -> list:
        """Retorna todos los productos como lista de dicts."""
        resultado = []
        for bucket in self._buckets:
            for _, v in bucket:
                resultado.append(v)
        return resultado

    def existe(self, codigo: str) -> bool:
        return self.buscar(codigo) is not None

    def total(self) -> int:
        return self._total

    def limpiar(self) -> None:
        self._buckets = [[] for _ in range(self._capacidad)]
        self._total = 0

    def cargar_desde_lista(self, productos: list) -> None:
        """Carga una lista de productos en la tabla hash."""
        self.limpiar()
        for p in productos:
            self.insertar(p["codigo"], p)

    def __repr__(self):
        return f"TablaHashProductos(total={self._total}, capacidad={self._capacidad})"


# ─────────────────────────────────────────────
#  Instancias globales (Singleton por proceso)
# ─────────────────────────────────────────────
pila_ventas    = PilaVentas(capacidad=20)
tabla_productos = TablaHashProductos(capacidad=64)
