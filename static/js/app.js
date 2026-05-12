/* ══════════════════════════════════════════
   VentasSys — Frontend Logic
   Consume API REST Flask + estructura de datos
   ══════════════════════════════════════════ */

'use strict';

// ── Estado global ──────────────────────────
const state = {
  currentSection: 'dashboard',
  charts: {},
  productoActual: null,
};

// ── Helpers ────────────────────────────────
const fmt = (n) => 'Q ' + Number(n).toLocaleString('es-GT', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const fmtNum = (n) => Number(n).toLocaleString('es-GT');
const $ = (id) => document.getElementById(id);

function toast(msg, type = 'ok') {
  const el = $('toast');
  el.textContent = msg;
  el.className = `toast show ${type}`;
  setTimeout(() => el.className = 'toast', 3000);
}

async function api(path, opts = {}) {
  try {
    const r = await fetch('/api' + path, opts);
    const data = await r.json();
    if (!r.ok) throw new Error(data.error || 'Error en servidor');
    return data;
  } catch (e) {
    toast(e.message, 'err');
    throw e;
  }
}

// ── Fecha de hoy para los inputs ───────────
function initDates() {
  const today = new Date().toISOString().split('T')[0];
  const month = new Date(); month.setDate(month.getDate() - 29);
  const monthStr = month.toISOString().split('T')[0];
  $('v-fecha-inicio').value = monthStr;
  $('v-fecha-fin').value = today;
  $('date-badge').textContent = new Date().toLocaleDateString('es-GT', { weekday:'short', year:'numeric', month:'short', day:'numeric' });
}

// ══ NAVEGACIÓN ══════════════════════════════
function showSection(name) {
  document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  $('section-' + name).classList.add('active');
  document.querySelector(`[data-section="${name}"]`).classList.add('active');
  $('page-title').textContent = { dashboard:'Dashboard', ventas:'Ventas', productos:'Productos', registrar:'Registrar Venta', estructuras:'Estructuras de Datos' }[name];
  state.currentSection = name;

  if (name === 'dashboard')   loadDashboard();
  if (name === 'ventas')      loadVentas();
  if (name === 'productos')   loadProductos();
  if (name === 'estructuras') loadEstructuras();
}

function refreshCurrent() { showSection(state.currentSection); }

// ══ DASHBOARD ═══════════════════════════════
async function loadDashboard() {
  try {
    const [resumen, diario, topProds, categorias] = await Promise.all([
      api('/analisis/resumen'),
      api('/analisis/diario?dias=30'),
      api('/analisis/top-productos?limite=5'),
      api('/analisis/por-categoria'),
    ]);

    // KPIs
    $('kpi-ingresos-hoy').textContent  = fmt(resumen.ingresos_hoy);
    $('kpi-ventas-hoy').textContent    = `${fmtNum(resumen.ventas_hoy)} transacciones`;
    $('kpi-ingresos-ayer').textContent = fmt(resumen.ingresos_ayer);
    $('kpi-ventas-ayer').textContent   = `${fmtNum(resumen.ventas_ayer)} transacciones`;
    $('kpi-ingresos-mes').textContent  = fmt(resumen.ingresos_mes);
    $('kpi-ventas-mes').textContent    = `${fmtNum(resumen.ventas_mes)} transacciones`;
    $('kpi-productos').textContent     = fmtNum(resumen.total_productos);
    $('pila-info').textContent         = `${resumen.pila_tamano} ventas en memoria`;
    $('hash-info') && ($('hash-info').textContent = `${resumen.hash_tamano} productos en caché`);

    renderChartDiario(diario.datos);
    renderChartCategoria(categorias.categorias);
    renderTopProductos(topProds.productos);
    $('db-status').textContent = 'Conectado';
  } catch { $('db-status').textContent = 'Sin conexión'; }
}

// ─ Chart diario ─
function renderChartDiario(datos) {
  const ctx = $('chart-diario').getContext('2d');
  if (state.charts.diario) state.charts.diario.destroy();

  state.charts.diario = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: datos.map(d => d.fecha.slice(5)),
      datasets: [{
        label: 'Ingresos',
        data: datos.map(d => d.ingresos),
        backgroundColor: 'rgba(245,200,66,.55)',
        borderColor: 'rgba(245,200,66,1)',
        borderWidth: 1,
        borderRadius: 3,
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { ticks: { color: '#6b7280', font: { family: 'Space Mono', size: 9 } }, grid: { color: '#2a2e38' } },
        y: { ticks: { color: '#6b7280', font: { family: 'Space Mono', size: 9 }, callback: v => 'Q' + v.toLocaleString() }, grid: { color: '#2a2e38' } },
      },
    }
  });
}

// ─ Chart categoría ─
function renderChartCategoria(cats) {
  const ctx = $('chart-categoria').getContext('2d');
  if (state.charts.cat) state.charts.cat.destroy();
  const colors = ['#f5c842','#60a5fa','#34d399','#f87171','#a78bfa','#fb923c'];
  state.charts.cat = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: cats.map(c => c.categoria),
      datasets: [{ data: cats.map(c => c.ingresos), backgroundColor: colors, borderWidth: 0 }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: {
        legend: { position: 'bottom', labels: { color: '#6b7280', font: { family: 'Space Mono', size: 9 }, boxWidth: 10 } },
      },
    }
  });
}

// ─ Top productos ─
function renderTopProductos(prods) {
  const max = prods[0]?.ingresos || 1;
  $('top-productos-list').innerHTML = prods.map((p, i) => `
    <div class="top-item">
      <span class="top-rank">#${i+1}</span>
      <div style="flex:1">
        <div class="top-name">${p.nombre}</div>
        <div style="font-size:.72rem;color:var(--muted);font-family:var(--font-mono)">${p.codigo} · ${fmtNum(p.unidades)} uds.</div>
      </div>
      <span class="top-cat">${p.categoria}</span>
      <div class="top-bar-wrap"><div class="top-bar-fill" style="width:${(p.ingresos/max*100).toFixed(1)}%"></div></div>
      <span class="top-amount">${fmt(p.ingresos)}</span>
    </div>
  `).join('');
}

// ══ VENTAS ══════════════════════════════════
async function loadVentas() {
  const fi = $('v-fecha-inicio').value;
  const ff = $('v-fecha-fin').value;
  const lm = $('v-limite').value;
  const data = await api(`/ventas?fecha_inicio=${fi}&fecha_fin=${ff}&limite=${lm}`);
  renderTablaVentas(data.ventas);
  $('pila-info').textContent = `${data.ventas.slice(0,20).length} ventas en pila`;
}

async function loadVentasRecientes() {
  const data = await api('/ventas/recientes');
  renderTablaVentas(data.ventas);
  $('pila-info').textContent = `${data.total} ventas en pila (LIFO)`;
  toast(`Pila cargada: ${data.total} ventas`, 'ok');
}

function renderTablaVentas(ventas) {
  const tbody = $('ventas-tbody');
  $('ventas-empty').style.display = ventas.length ? 'none' : 'block';
  tbody.innerHTML = ventas.map((v, i) => `
    <tr>
      <td class="mono">${v.id}</td>
      <td class="mono">${v.codigo}</td>
      <td>${v.nombre}</td>
      <td><span class="badge badge-hash">${v.categoria}</span></td>
      <td class="mono">${v.cantidad}</td>
      <td class="mono">${fmt(v.precio_unitario)}</td>
      <td class="amount">${fmt(v.total)}</td>
      <td>${v.vendedor}</td>
      <td class="mono">${v.fecha_venta}</td>
    </tr>
  `).join('');
}

// ══ PRODUCTOS ═══════════════════════════════
async function loadProductos() {
  const data = await api('/productos');
  renderTablaProductos(data.productos, data.fuente);
  $('hash-info').textContent = `${data.total} productos en caché`;
  $('producto-detalle').style.display = 'none';
}

async function buscarProducto() {
  const codigo = $('p-codigo').value.trim().toUpperCase();
  if (!codigo) { toast('Ingresa un código', 'err'); return; }
  const data = await api(`/productos/${codigo}`);
  const p = data.producto;
  const fuente = data.fuente;

  $('producto-detalle').style.display = 'grid';
  $('producto-detalle').innerHTML = `
    <div class="pd-field"><span>Código</span><strong>${p.codigo}</strong></div>
    <div class="pd-field"><span>Nombre</span><strong>${p.nombre}</strong></div>
    <div class="pd-field"><span>Categoría</span><strong>${p.categoria}</strong></div>
    <div class="pd-field"><span>Precio</span><strong style="color:var(--accent)">${fmt(p.precio)}</strong></div>
    <div class="pd-field"><span>Stock</span><strong>${p.stock}</strong></div>
    <div class="pd-field"><span>Fuente</span><strong><span class="badge ${fuente==='hash_table'?'badge-hash':'badge-db'}">${fuente}</span></strong></div>
  `;
  toast(`Producto encontrado vía ${fuente}`, 'ok');
}

function renderTablaProductos(prods, fuente) {
  $('productos-tbody').innerHTML = prods.map(p => `
    <tr>
      <td class="mono">${p.codigo}</td>
      <td>${p.nombre}</td>
      <td><span class="badge badge-hash">${p.categoria}</span></td>
      <td class="amount">${fmt(p.precio)}</td>
      <td class="mono">${p.stock}</td>
      <td><span class="badge ${fuente==='hash_table'?'badge-hash':'badge-db'}">${fuente||'mysql'}</span></td>
    </tr>
  `).join('');
}

// ══ REGISTRAR VENTA ══════════════════════════
let _precioActual = 0;

async function verificarProducto() {
  const codigo = $('f-codigo').value.trim().toUpperCase();
  if (!codigo) { toast('Ingresa un código de producto', 'err'); return; }
  try {
    const data = await api(`/productos/${codigo}`);
    const p = data.producto;
    _precioActual = parseFloat(p.precio);
    state.productoActual = p;
    $('f-producto-info').style.display = 'block';
    $('f-producto-info').innerHTML = `✓ ${p.nombre} · ${p.categoria} · ${fmt(p.precio)} · Stock: ${p.stock}`;
    calcTotal();
    toast(`Producto verificado vía ${data.fuente}`, 'ok');
  } catch {
    $('f-producto-info').style.display = 'none';
    state.productoActual = null;
    _precioActual = 0;
  }
}

function calcTotal() {
  const qty = parseInt($('f-cantidad').value) || 0;
  $('f-total').textContent = fmt(_precioActual * qty);
}

async function registrarVenta() {
  const codigo   = $('f-codigo').value.trim().toUpperCase();
  const cantidad = parseInt($('f-cantidad').value);
  const vendedor = $('f-vendedor').value.trim();
  const msg = $('form-msg');

  if (!codigo || !cantidad || !vendedor) {
    msg.textContent = '✖ Completa todos los campos requeridos';
    msg.className = 'form-msg err'; msg.style.display = 'block';
    return;
  }

  try {
    const data = await api('/ventas', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ producto_codigo: codigo, cantidad, vendedor }),
    });
    msg.textContent = `✔ Venta registrada — ID: ${data.venta.id} · Total: ${fmt(data.venta.total)}`;
    msg.className = 'form-msg ok'; msg.style.display = 'block';
    $('f-codigo').value = ''; $('f-cantidad').value = 1; $('f-vendedor').value = '';
    $('f-producto-info').style.display = 'none';
    $('f-total').textContent = 'Q 0.00';
    _precioActual = 0; state.productoActual = null;
    toast('Venta registrada y agregada a la pila', 'ok');
  } catch (e) {
    msg.textContent = `✖ ${e.message}`;
    msg.className = 'form-msg err'; msg.style.display = 'block';
  }
}

// ══ ESTRUCTURAS ══════════════════════════════
async function loadEstructuras() {
  const data = await api('/estructuras/estado');
  $('s-pila-tam').textContent  = data.pila.tamano;
  $('s-hash-tam').textContent  = data.tabla_hash.total;

  // Peek
  const peek = data.pila.peek;
  $('pila-peek').innerHTML = peek
    ? `ID: ${peek.id || '—'} | ${peek.nombre || '—'} | ${fmt(peek.total || 0)} | ${peek.vendedor || '—'} | ${peek.fecha_venta || '—'}`
    : '<span style="color:var(--muted)">Pila vacía — carga ventas primero</span>';

  // Pila visual
  const ventas = await api('/ventas/recientes');
  const items = ventas.ventas || [];
  $('pila-contenido').innerHTML = items.length
    ? items.map((v, i) => `
        <div class="pila-item ${i===0?'top':''}">
          <span>${i===0?'▲ CIMA ':'     '}${v.nombre||'—'}</span>
          <span class="pila-pos">[${i}] ${fmt(v.total||0)}</span>
        </div>
      `).join('') + `<div class="pila-item" style="opacity:.4;border-style:dashed"><span>─── FONDO ───</span></div>`
    : '<div style="color:var(--muted);font-size:.75rem;padding:.5rem">Sin ventas en pila</div>';

  // Hash visual — 64 buckets
  const total = data.tabla_hash.total;
  const cap   = 64;
  const filled = Math.min(total, cap);
  const buckets = Array.from({ length: cap }, (_, i) => i < filled);
  // Shuffle deterministically
  let arr = [...buckets];
  $('hash-visual').innerHTML = arr.map((f, i) =>
    `<div class="hash-bucket ${f ? 'filled' : ''}" title="Bucket ${i}">${f ? '■' : '·'}</div>`
  ).join('');
}

// ══ INIT ════════════════════════════════════
document.addEventListener('DOMContentLoaded', () => {
  initDates();
  loadDashboard();
});
