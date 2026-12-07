// El navegador solo conoce al frontend (localhost:8080).
// Las rutas /api/* y /health son reenviadas por Nginx al servicio "api"
// dentro de la red de Docker Compose (ver config/nginx.conf).
const estadoEl = document.getElementById("estado");
const tablaEl = document.getElementById("tabla-documentos");
const selectEl = document.getElementById("categoria");
const contadorEl = document.getElementById("contador");

async function comprobarEstado() {
  try {
    const r = await fetch("/health");
    const d = await r.json();
    estadoEl.className = "estado " + (d.status === "ok" ? "ok" : "error");
    estadoEl.textContent =
      `Servicio API: ${d.status.toUpperCase()} · entorno ${d.entorno} · v${d.version} · ${d.documentos_cargados} documentos`;
  } catch (e) {
    estadoEl.className = "estado error";
    estadoEl.textContent = "Servicio API no disponible";
  }
}

async function cargarCategorias() {
  const r = await fetch("/api/categorias");
  const d = await r.json();
  d.categorias.forEach((c) => {
    const opt = document.createElement("option");
    opt.value = c.nombre;
    opt.textContent = `${c.nombre} (${c.cantidad})`;
    selectEl.appendChild(opt);
  });
}

async function cargarDocumentos(categoria = "") {
  const url = categoria ? `/api/documentos?categoria=${encodeURIComponent(categoria)}` : "/api/documentos";
  try {
    const r = await fetch(url);
    const d = await r.json();
    contadorEl.textContent = `${d.total} documento(s)`;
    tablaEl.innerHTML = "";
    d.documentos.forEach((doc) => {
      const tr = document.createElement("tr");
      [doc.codigo, doc.titulo, doc.categoria, doc.version, doc.responsable, doc.actualizado, doc.estado]
        .forEach((valor) => {
          const td = document.createElement("td");
          td.textContent = valor; // textContent evita inyección de HTML
          tr.appendChild(td);
        });
      tablaEl.appendChild(tr);
    });
  } catch (e) {
    tablaEl.innerHTML = '<tr><td colspan="7">No fue posible obtener el catálogo desde la API.</td></tr>';
  }
}

selectEl.addEventListener("change", () => cargarDocumentos(selectEl.value));
comprobarEstado();
cargarCategorias();
cargarDocumentos();
