# Sistema de Registro y Análisis de Ventas
**Flask + MySQL + REST API + Estructuras de Datos**

---

## Estructura del proyecto

```
ventas_railway/
├── app.py                  ← Punto de entrada Flask
├── database.py             ← Configuración y conexión MySQL
├── structures.py           ← Pila (Stack) + Tabla Hash
├── requirements.txt        ← Dependencias Python
├── Procfile                ← Comando de arranque para Railway
├── db_setup.sql            ← Script SQL (referencia)
│
├── api/
│   ├── __init__.py
│   ├── routes.py           ← Endpoints REST (/api/...)
│   └── views.py            ← Ruta HTML principal
│
├── templates/
│   └── index.html          ← Frontend SPA
│
└── static/
    ├── css/style.css
    └── js/app.js
```

---

## Deploy en Railway (paso a paso)

### 1. Subir el código a GitHub
```bash
git init
git add .
git commit -m "first commit"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/TU_REPO.git
git push -u origin main
```

### 2. Crear proyecto en Railway
1. Ve a [railway.app](https://railway.app) e inicia sesión con GitHub
2. Click en **"New Project"**
3. Selecciona **"Deploy from GitHub repo"**
4. Elige tu repositorio

### 3. Agregar base de datos MySQL
1. En tu proyecto Railway, click en **"+ New"**
2. Selecciona **"Database → MySQL"**
3. Railway crea la BD y conecta las variables automáticamente

### 4. Variables de entorno (Railway las inyecta solas)
Railway configura estas variables automáticamente al agregar MySQL:
- `MYSQLHOST`
- `MYSQLPORT`
- `MYSQLUSER`
- `MYSQLPASSWORD`
- `MYSQLDATABASE`

Solo necesitas agregar manualmente:
- `SECRET_KEY` → cualquier string secreto largo

### 5. Deploy
Railway detecta el `Procfile` y hace el deploy automáticamente.
Tu app estará disponible en una URL tipo:
`https://tu-proyecto.up.railway.app`

---

## Desarrollo local

### 1. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 2. Configurar variables de entorno locales
Crea un archivo `.env` (no se sube a GitHub):
```
MYSQLHOST=localhost
MYSQLPORT=3306
MYSQLUSER=root
MYSQLPASSWORD=tu_password
MYSQLDATABASE=ventas_db
SECRET_KEY=mi_clave_secreta
```

### 3. Ejecutar
```bash
python app.py
```

Acceder en: **http://localhost:5000**

---

## API REST — Endpoints

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/ventas` | Ventas con filtros (fecha, límite) |
| GET | `/api/ventas/recientes` | Ventas desde la Pila LIFO |
| POST | `/api/ventas` | Registrar nueva venta |
| GET | `/api/productos` | Todos los productos |
| GET | `/api/productos/<codigo>` | Buscar producto O(1) |
| POST | `/api/productos` | Crear producto |
| GET | `/api/analisis/resumen` | KPIs del dashboard |
| GET | `/api/analisis/diario` | Ventas agrupadas por día |
| GET | `/api/analisis/top-productos` | Productos más vendidos |
| GET | `/api/analisis/por-categoria` | Ingresos por categoría |
| GET | `/api/estructuras/estado` | Estado de pila y tabla hash |
