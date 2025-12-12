/* main.js - Integrado y listo
   Guarda este archivo como main.js y enlázalo con <script src="main.js" defer></script>
*/

/* ----------------------------
   Estado inicial
   ---------------------------- */
const state = {
  historialNumeros: JSON.parse(localStorage.getItem('historialNumeros') || '[]'),
  config: JSON.parse(localStorage.getItem('ruletaConfig') || '{}'),
  patronActivo: false,
  patronActual: [],
  etapaActual: 0,
  usarMartingala: false,
  modoMartingala: 1,  // 1 = conteo, 2 = escalonada
  niveles: [500, 1000, 2000, 4000, 8000, 16000],
  saldoMartingala: 0,
  nivelMartingala: 0,
  apuestaActual: 1000,
  valorApuestaBase: 1000
};

/* ----------------------------
   Datos / Mapas
   ---------------------------- */
const ruletaColores = (() => {
  const el = document.getElementById('ruleta-colores-data');
  if (!el) return {};
  try { return JSON.parse(el.textContent); } catch(e) { console.error('JSON ruleta-colores-data inválido', e); return {}; }
})();

// Patrones completos de colores (número -> [C, D, E])
// Sincronizado con el Python mejorado
const patronColores = {
  0: ["verde", "verde", "verde"],
  1: ["rojo", "rojo", "negro"], 2: ["rojo", "rojo", "rojo"], 3: ["rojo", "negro", "rojo"],
  4: ["negro", "negro", "negro"], 5: ["rojo", "negro", "rojo"], 6: ["negro", "negro", "negro"],
  7: ["rojo", "negro", "rojo"], 8: ["negro", "negro", "rojo"], 9: ["rojo", "negro", "rojo"],
  10: ["negro", "negro", "rojo"], 11: ["negro", "negro", "rojo"], 12: ["rojo", "rojo", "negro"],
  13: ["negro", "rojo", "negro"], 14: ["rojo", "rojo", "negro"], 15: ["negro", "rojo", "rojo"],
  16: ["rojo", "negro", "rojo"], 17: ["negro", "rojo", "negro"], 18: ["rojo", "negro", "rojo"],
  19: ["rojo", "negro", "rojo"], 20: ["negro", "rojo", "rojo"], 21: ["rojo", "rojo", "rojo"],
  22: ["negro", "rojo", "rojo"], 23: ["rojo", "negro", "rojo"], 24: ["negro", "rojo", "negro"],
  25: ["rojo", "negro", "rojo"], 26: ["negro", "negro", "rojo"], 27: ["rojo", "rojo", "negro"],
  28: ["negro", "negro", "rojo"], 29: ["negro", "negro", "rojo"], 30: ["rojo", "negro", "rojo"],
  31: ["negro", "rojo", "rojo"], 32: ["rojo", "negro", "rojo"], 33: ["negro", "negro", "rojo"],
  34: ["rojo", "rojo", "rojo"], 35: ["negro", "negro", "negro"], 36: ["rojo", "rojo", "rojo"]
};

/* ----------------------------
   Utilidades
   ---------------------------- */
function qs(sel, root = document) { return root.querySelector(sel); }
function qsa(sel, root = document) { return Array.from(root.querySelectorAll(sel)); }
function saveState(){
  // truncar historial en storage para evitar crecimientos infinitos (guardar últimas 200 entradas)
  const maxKeep = 200;
  if (Array.isArray(state.historialNumeros) && state.historialNumeros.length > maxKeep) {
    state.historialNumeros = state.historialNumeros.slice(-maxKeep);
  }
  localStorage.setItem('historialNumeros', JSON.stringify(state.historialNumeros));
  localStorage.setItem('ruletaConfig', JSON.stringify(state.config));
}

/* ----------------------------
   Navegación entre secciones
   ---------------------------- */
// nota: seleccionar todos los hijos directos de main para incluir nav#ruleta-menu
const sections = qsa('main > *');
// función para mostrar una sección y mover el panel de info dentro
function mostrarSeccion(id) {
  const all = sections;
  const target = document.getElementById(id);
  const infoPanel = qs('#info-rapida');

  all.forEach(s => {
    const isTarget = s.id === id;
    s.hidden = !isTarget;
    if (isTarget) {
      s.removeAttribute('aria-hidden');
      // mover foco al primer control visible para accesibilidad
      const foco = s.querySelector('button, [href], input, select, [tabindex]:not([tabindex="-1"])');
      if (foco) foco.focus();
      // si existe el panel de info, muévelo dentro de la sección objetivo (al final)
      if (infoPanel) {
        if (!s.contains(infoPanel)) {
          s.appendChild(infoPanel);
        }
        infoPanel.hidden = false;
        infoPanel.setAttribute('aria-hidden', 'false');
      }
    } else {
      s.setAttribute('aria-hidden', 'true');
    }
  });

  // Secciones donde NO queremos mostrar info-rapida (puedes ajustar)
  const seccionesSinInfo = ['estadisticas', 'top-numeros'];
  if (infoPanel) {
    if (seccionesSinInfo.includes(id)) {
      infoPanel.hidden = true;
      infoPanel.setAttribute('aria-hidden', 'true');
    } else {
      infoPanel.hidden = false;
      infoPanel.setAttribute('aria-hidden', 'false');
    }
  }

  // llamadas específicas para renderizado cuando se abre la sección
  if (id === 'estadisticas') renderChartAndTotals();
  if (id === 'historial') renderHistorialTable();
  if (id === 'top-numeros') renderTopList();
  if (id === 'predicciones') renderPredicciones();
}

/* ----------------------------
   Delegación general para clicks (unificado)
   ---------------------------- */
document.addEventListener('click', (e) => {
  // delegación data-action
  const actionBtn = e.target.closest('[data-action]');
  if (actionBtn) {
    const action = actionBtn.dataset.action;
    switch(action){
      case 'ingresar-numero': mostrarSeccion('ingresar-numero'); break;
      case 'cargar-archivo': mostrarSeccion('simulacion-archivo'); break;
      case 'estadisticas-colores': mostrarSeccion('estadisticas'); break;
      case 'top-numeros': mostrarSeccion('top-numeros'); break;
      case 'simulacion-archivo': mostrarSeccion('simulacion-archivo'); break;
      case 'prediccion-ultimos-5': mostrarSeccion('predicciones'); break;
      case 'prediccion-par-impar': mostrarSeccion('predicciones'); break;
      case 'ver-historial': mostrarSeccion('historial'); break;
      case 'estado-bd': mostrarSeccion('estado-bd'); break;
      default: console.log('Acción no manejada:', action);
    }
    return;
  }

  // botones específicos
  const btn = e.target.closest('#btn-ir-menu-ruleta, #btn-guardar-config');
  if (!btn) return;
  if (btn.id === 'btn-ir-menu-ruleta') mostrarSeccion('ruleta-menu');
  if (btn.id === 'btn-guardar-config') {
    const oponente = qs('#select-oponente') ? qs('#select-oponente').value : '';
    const simulacion = qs('#select-simulacion') ? qs('#select-simulacion').value : 'sin';
    const apuesta = Number(qs('#select-apuesta') ? qs('#select-apuesta').value : state.apuestaActual || 1000);
    
    state.config = { oponente, simulacion, apuesta };
    state.usarMartingala = simulacion !== 'sin';
    state.modoMartingala = simulacion === 'conteo' ? 1 : (simulacion === 'escalonada' ? 2 : 0);
    state.valorApuestaBase = apuesta;
    state.apuestaActual = apuesta;
    
    // Si activa martingala, inicializar niveles
    if (state.usarMartingala && state.modoMartingala === 2) {
      // Intentar obtener niveles personalizados si los hay
      const nivelesInput = qs('#input-niveles-martingala');
      if (nivelesInput && nivelesInput.value) {
        try {
          state.niveles = nivelesInput.value.split(',').map(n => parseInt(n.trim()));
        } catch(e) {
          console.warn('Niveles inválidos, usando por defecto');
        }
      }
    }
    
    // Reinicializar estado martingala
    state.saldoMartingala = 0;
    state.nivelMartingala = 0;
    state.apuestaActual = state.valorApuestaBase;
    
    saveState();
    alert('Configuración guardada localmente ✅');
  }
});

/* ----------------------------
   Render Buttons container delegation
   ---------------------------- */
const botonesContainer = qs('#botones-insert');
if (botonesContainer) {
  botonesContainer.addEventListener('click', (e) => {
    const btn = e.target.closest('.ruleta-btn');
    if (!btn) return;
    const num = Number(btn.dataset.num);
    procesarNumero(num);
  });
}

/* ----------------------------
   Enviar número (botón)
   ---------------------------- */
if (qs('#btn-enviar-numero')) {
  qs('#btn-enviar-numero').addEventListener('click', () => {
    const raw = qs('#input-numero') ? qs('#input-numero').value : '';
    const val = Number(raw);
    if (!Number.isInteger(val) || val < 0 || val > 36) {
      alert('Ingresa un número válido entre 0 y 36.');
      return;
    }
    procesarNumero(val);
    if (qs('#input-numero')) qs('#input-numero').value = '';
  });
}

/* ----------------------------
   Lógica: analizarPatron (mejorada con patrones dinámicos)
   Sincronizado exactamente con Python
   ---------------------------- */
function analizarPatron(numero) {
  // Si cae 0 -> reinicia
  if (numero === 0) {
    state.patronActivo = false;
    state.patronActual = [];
    state.etapaActual = 0;
    return "Cayó 0. El patrón se reinicia automáticamente.";
  }

  const colorReal = ruletaColores[String(numero)];
  if (!colorReal) {
    // Número sin definición en ruleta
    state.patronActivo = false;
    state.patronActual = [];
    state.etapaActual = 0;
    return `Número ${numero} sin mapeo de color. Se reinicia.`;
  }

  // Si no hay patrón activo, activar el del número
  if (!state.patronActivo) {
    // Usar patrón del número actual si existe, sino usar uno por defecto
    state.patronActual = patronColores[numero] ? [...patronColores[numero]] : ["rojo", "negro", "rojo"];
    state.patronActivo = true;
    state.etapaActual = 0;
    
    const colorEsperado = state.patronActual[state.etapaActual];
    if (colorReal === colorEsperado) {
      state.etapaActual += 1;
      return `Patrón activado con número ${numero}. Acierto en etapa C. Esperando etapa D...`;
    } else {
      state.patronActivo = false;
      state.patronActual = [];
      state.etapaActual = 0;
      return `Patrón activado con número ${numero}. Fallo en etapa C (esperado ${colorEsperado}, salió ${colorReal}). Se reinicia.`;
    }
  }

  // Si hay patrón activo, comparar con etapa esperada
  if (state.etapaActual >= 3) {
    // Patrón ya finalizó
    state.patronActivo = false;
    state.patronActual = [];
    state.etapaActual = 0;
    return "El patrón ya había finalizado. Se reinicia.";
  }

  const colorEsperado = state.patronActual[state.etapaActual];
  if (colorReal === colorEsperado) {
    // Acierto en esta etapa
    state.etapaActual += 1;
    if (state.etapaActual === 3) {
      // Completó exitosamente
      state.patronActivo = false;
      state.patronActual = [];
      state.etapaActual = 0;
      return "✅ Acierto en etapa E. ¡Patrón completo exitoso! Se reinicia desde C.";
    } else {
      const letraActual = String.fromCharCode(67 + state.etapaActual - 1);
      const letraSiguiente = String.fromCharCode(67 + state.etapaActual);
      const proxColor = state.patronActual[state.etapaActual];
      return `✅ Acierto en etapa ${letraActual}. Próximo color esperado: ${proxColor} (etapa ${letraSiguiente})`;
    }
  } else {
    // Fallo en esta etapa
    const letraFallo = String.fromCharCode(67 + state.etapaActual);
    let mensaje = `❌ Fallo en etapa ${letraFallo}. Color esperado: ${colorEsperado}. Salió: ${colorReal}. Se reinicia.`;
    
    // Nota especial si fallo en E (útil para martingala)
    if (letraFallo === 'E') {
      mensaje += " [fallo_etapa_E]";
    }
    
    // Reiniciar patrón
    state.patronActivo = false;
    state.patronActual = [];
    state.etapaActual = 0;
    
    return mensaje;
  }
}

/* ----------------------------
   Procesar resultado martingala (sincronizado con Python)
   Actualiza saldo y nivel según el resultado del patrón
   ---------------------------- */
function procesarResultadoMartingala(resultadoPatron) {
  if (!state.usarMartingala) return;

  const txt = resultadoPatron.toLowerCase();
  
  // Detectar acierto o fallo en etapa E
  const aciertoE = txt.includes('acierto en etapa e') || txt.includes('patrón completo exitoso');
  const falloE = txt.includes('fallo_etapa_e') || txt.includes('fallo en etapa e');

  if (state.modoMartingala === 1) {
    // Modo conteo simple (+1 / -1)
    if (aciertoE) {
      state.saldoMartingala += 1;
    } else if (falloE) {
      state.saldoMartingala -= 1;
    }
  } else {
    // Modo martingala escalonada
    if (aciertoE) {
      // Gana: suma la apuesta actual y reinicia nivel
      state.saldoMartingala += state.apuestaActual;
      state.nivelMartingala = 0;
      state.apuestaActual = state.niveles[0];
    } else if (falloE) {
      // Pierde: resta la apuesta y sube de nivel
      state.saldoMartingala -= state.apuestaActual;
      state.nivelMartingala += 1;
      if (state.nivelMartingala >= state.niveles.length) {
        // Alcanza nivel máximo: queda en el último
        state.nivelMartingala = state.niveles.length - 1;
      }
      state.apuestaActual = state.niveles[state.nivelMartingala];
    }
  }
}
function procesarNumero(numero) {
  try {
    // Validar entrada
    if (!(Number.isInteger(numero) && numero >= 0 && numero <= 36)) {
      console.warn('Número fuera de rango:', numero);
      return;
    }
    
    // Registrar en historial
    state.historialNumeros.push(numero);
    
    // Obtener color
    const color = ruletaColores[String(numero)] || 'desconocido';
    
    // Analizar patrón
    const resultadoPatron = analizarPatron(numero);
    
    // Procesar martingala
    procesarResultadoMartingala(resultadoPatron);
    
    // Guardar estado
    saveState();

    // Actualizar UI
    pushHistorialRow(numero, color, resultadoPatron);
    renderInlineHistory();
    renderChartAndTotals();

    // Mostrar información del patrón al usuario
    console.log(`▶ ${resultadoPatron}`);
    if (state.usarMartingala) {
      if (state.modoMartingala === 1) {
        console.log(`📊 Saldo martingala (conteo): ${state.saldoMartingala}`);
      } else {
        console.log(`📊 Saldo martingala: ${state.saldoMartingala} | Próxima apuesta: $${state.apuestaActual}`);
      }
    }

    // Actualizar info-rapida (panel de predicción)
    updateInfoPanel(numero, resultadoPatron);
  } catch(err) {
    console.error('Error procesando número:', err);
  }
}

/* ----------------------------
   Renderizado: Inline historial
   ---------------------------- */
function renderInlineHistory(limit = 10) {
  const container = qs('#numeros-seleccionados');
  if (!container) return;
  container.innerHTML = '';
  const last = state.historialNumeros.slice(-limit);
  last.forEach(n => {
    const btn = document.createElement('button');
    btn.className = 'ruleta-btn historial-pill ' + 'color-' + (ruletaColores[String(n)] || 'desconocido');
    btn.textContent = n;
    btn.setAttribute('aria-label', `Último número ${n}`);
    container.appendChild(btn);
  });
}

/* ----------------------------
   Renderizado: Agregar fila a tabla historial (con información mejorada)
   ---------------------------- */
function pushHistorialRow(numero, color, resultado_patron) {
  const tbody = qs('#historial-table tbody');
  if (!tbody) return;
  
  const tpl = document.getElementById('historial-row-template');
  const clone = tpl.content.cloneNode(true);
  
  clone.querySelector('.col-num').textContent = numero;
  clone.querySelector('.col-color').textContent = color;
  
  // Saldo martingala (solo si está activa)
  if (state.usarMartingala) {
    clone.querySelector('.col-saldo').textContent = `$${state.saldoMartingala}`;
  } else {
    clone.querySelector('.col-saldo').textContent = 'N/A';
  }
  
  // Próximo color esperado si hay patrón activo
  const prox = state.patronActivo && state.etapaActual < state.patronActual.length 
    ? `${state.patronActual[state.etapaActual]} (${String.fromCharCode(67 + state.etapaActual)})` 
    : 'No activo';
  clone.querySelector('.col-prox').textContent = prox;
  
  // Acierto (basado en resultado del patrón)
  const acierto = resultado_patron.toLowerCase().includes('acierto') ? 'Sí' 
                : resultado_patron.toLowerCase().includes('fallo') ? 'No' 
                : 'N/A';
  clone.querySelector('.col-acierto').textContent = acierto;
  
  // Apuesta sugerida
  if (state.usarMartingala && state.modoMartingala === 2) {
    clone.querySelector('.col-apuesta').textContent = `$${state.apuestaActual}`;
  } else {
    clone.querySelector('.col-apuesta').textContent = state.apuestaActual ? `$${state.apuestaActual}` : 'N/A';
  }

  tbody.appendChild(clone);
  // Limitar a últimas 100 entradas
  while (tbody.children.length > 100) {
    tbody.removeChild(tbody.firstElementChild);
  }
}

/* ----------------------------
   Render Top 15
   ---------------------------- */
function renderTopList() {
  const list = qs('#top-list');
  if (!list) return;
  list.innerHTML = '';
  const counts = {};
  for (const n of state.historialNumeros) counts[n] = (counts[n] || 0) + 1;
  const sorted = Object.entries(counts).sort((a,b) => b[1] - a[1]).slice(0,15);
  if (sorted.length === 0) {
    const li = document.createElement('li');
    li.textContent = 'No hay datos aún.';
    list.appendChild(li);
    return;
  }
  for (const [num, cant] of sorted) {
    const li = document.createElement('li');
    const strong = document.createElement('strong');
    strong.textContent = num;
    li.appendChild(strong);
    li.appendChild(document.createTextNode(` - ${cant} veces`));
    list.appendChild(li);
  }
}

/* ----------------------------
   Totales y Chart.js
   ---------------------------- */
let chartColors = null;
function computeColorTotals() {
  const totals = { rojo:0, negro:0, verde:0 };
  for (const n of state.historialNumeros) {
    const c = ruletaColores[String(n)];
    if (c in totals) totals[c]++;
  }
  return totals;
}
function renderChartAndTotals() {
  const totals = computeColorTotals();
  if (qs('#total-rojo')) qs('#total-rojo').textContent = `Rojos: ${totals.rojo}`;
  if (qs('#total-negro')) qs('#total-negro').textContent = `Negros: ${totals.negro}`;
  if (qs('#total-verde')) qs('#total-verde').textContent = `Verdes: ${totals.verde}`;

  const canvas = qs('#chart-colors');
  if (!canvas) return;
  if (typeof Chart !== 'undefined') {
    const data = [totals.rojo, totals.negro, totals.verde];
    if (!chartColors) {
      chartColors = new Chart(canvas.getContext('2d'), {
        type: 'pie',
        data: { labels: ['Rojo','Negro','Verde'], datasets: [{ data, backgroundColor: ['#e53935', '#222222', '#43a047'] }] },
        options: { responsive:true, plugins: { legend: { position: 'bottom' } } }
      });
    } else {
      chartColors.data.datasets[0].data = data;
      chartColors.update();
    }
  } else {
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0,0,canvas.width, canvas.height);
    ctx.fillStyle = '#fff';
    ctx.font = '16px sans-serif';
    ctx.fillText(`R:${totals.rojo}  N:${totals.negro}  V:${totals.verde}`, 12, 20);
  }
}

/* ----------------------------
   FileReader: simulación desde archivo
   ---------------------------- */
if (qs('#btn-procesar-simulacion')) {
  qs('#btn-procesar-simulacion').addEventListener('click', () => {
    const fileInput = qs('#input-file');
    if (!fileInput || !fileInput.files || fileInput.files.length === 0) { alert('Selecciona un archivo .txt'); return; }
    const file = fileInput.files[0];
    const reader = new FileReader();
    reader.onload = (ev) => {
      const content = ev.target.result;
      const numsRaw = content.replace(/\r/g, '').split(/[\n,]+/).map(s => s.trim()).filter(Boolean);
      const nums = numsRaw.map(x => Number(x)).filter(n => Number.isInteger(n) && n >= 0 && n <= 36);
      if (nums.length === 0) { alert('No se encontraron números válidos (0-36) en el archivo'); return; }
      for (const n of nums) procesarNumero(n);
      alert(`Procesadas ${nums.length} entradas desde el archivo.`);
      mostrarSeccion('simulacion-archivo');
    };
    reader.onerror = () => alert('Error leyendo el archivo');
    reader.readAsText(file, 'utf-8');
  });
}

/* ----------------------------
   Exportar historial a CSV (con sanitización)
   ---------------------------- */
function escapeForCsvCell(text) {
  if (text == null) return '""';
  const t = String(text);
  // si empieza con = + - @ -> prefija con apostrofe para neutralizar fórmulas
  const safe = (/^[=+\-@]/.test(t)) ? `'${t}` : t;
  return `"${safe.replace(/"/g,'""')}"`;
}

if (qs('#btn-exportar-csv')) {
  qs('#btn-exportar-csv').addEventListener('click', () => {
    const tbody = qs('#historial-table tbody');
    const rows = tbody ? tbody.children : [];
    if (!rows.length) { alert('No hay historial para exportar'); return; }
    const header = ['Número','Color','Saldo','Próx Patrón','Acierto','Apuesta'];
    const csv = [header.join(',')];
    for (const r of rows) {
      const cells = Array.from(r.querySelectorAll('td')).map(td => escapeForCsvCell(td.textContent));
      csv.push(cells.join(','));
    }
    const blob = new Blob([csv.join('\n')], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `historial_ruleta_${new Date().toISOString().replace(/[:.]/g,'-')}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  });
}

/* ----------------------------
   Guardar / descargar historial
   ---------------------------- */
if (qs('#btn-guardar-historial')) {
  qs('#btn-guardar-historial').addEventListener('click', () => { saveState(); alert('Historial y configuración guardados en localStorage ✅'); });
}
if (qs('#btn-descargar-historial')) {
  qs('#btn-descargar-historial').addEventListener('click', () => {
    const data = { historial: state.historialNumeros, config: state.config };
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `ruleta_export_${new Date().toISOString().slice(0,19).replace(/[:T]/g,'-')}.json`;
    a.click();
    URL.revokeObjectURL(url);
  });
}

/* ----------------------------
   Renderizar predicciones de los últimos 5 números
   Mejorado para usar PATRON_COLORES dinámicamente
   ---------------------------- */
function renderPredicciones() {
  const container = qs('#ultimos-5');
  if (!container) return;
  
  container.innerHTML = '';
  const last5 = state.historialNumeros.slice(-5);
  
  if (last5.length < 5) {
    const p = document.createElement('p');
    p.textContent = 'Debes tener al menos 5 números en el historial para hacer predicciones.';
    container.appendChild(p);
    if (qs('#prediccion-result')) qs('#prediccion-result').innerHTML = '';
    return;
  }

  // Mostrar los últimos 5 números visualmente
  last5.forEach(n => {
    const c = ruletaColores[String(n)] || 'desconocido';
    const card = document.createElement('div');
    card.className = 'card';
    const numEl = document.createElement('div');
    numEl.style.fontSize = '20px';
    numEl.style.fontWeight = '700';
    numEl.textContent = n;
    const colorEl = document.createElement('div');
    colorEl.style.opacity = '.9';
    colorEl.textContent = c;
    card.appendChild(numEl);
    card.appendChild(colorEl);
    container.appendChild(card);
  });

  // Análisis de patrones
  const coloresUltimos = last5.map(n => ruletaColores[String(n)]);
  
  // Mostrar análisis simple
  const resDiv = qs('#prediccion-result');
  if (!resDiv) return;
  resDiv.innerHTML = '';

  // Información de los últimos 5
  const header = document.createElement('div');
  header.innerHTML = '<strong>Análisis de últimos 5:</strong>';
  resDiv.appendChild(header);

  const infoDiv = document.createElement('div');
  infoDiv.innerHTML = `
    Colores: ${coloresUltimos.join(' → ')}<br/>
    Total en historial: ${state.historialNumeros.length} números
  `;
  resDiv.appendChild(infoDiv);

  // Tendencias
  const counts = { rojo: 0, negro: 0, verde: 0 };
  for (const c of coloresUltimos) {
    if (c in counts) counts[c]++;
  }
  
  const tendDiv = document.createElement('div');
  tendDiv.style.marginTop = '8px';
  tendDiv.innerHTML = `<strong>Tendencia (últimos 5):</strong><br/>
    Rojo: ${counts.rojo} | Negro: ${counts.negro} | Verde: ${counts.verde}
  `;
  resDiv.appendChild(tendDiv);
}

/* ----------------------------
   Predicción + Apuesta: helpers
   ---------------------------- */
/* ----------------------------
   Predicción de colores basada en últimos 5 números
   Usa PATRON_COLORES para encontrar coincidencias
   ---------------------------- */
function predictColorFromPatterns() {
  const last5 = state.historialNumeros.slice(-5);
  if (last5.length < 5) {
    return { match: false, patterns: [], nextColorCandidates: [] };
  }

  // Obtener colores de los últimos 5
  const coloresUltimos = last5.map(n => ruletaColores[String(n)]);
  
  // Secuencia ABCD (primeros 4)
  const secABCD = coloresUltimos.slice(0, 4);
  
  // Buscar patrones que coincidan con ABCD
  const matches = [];
  for (const [numPat, patron] of Object.entries(patronColores)) {
    // El patrón contiene [C, D, E], pero nosotros buscamos en una secuencia de 5
    // Los últimos 5 números representan [A, B, C, D, E] en colores
    // Necesitamos encontrar patrones donde sus primeros 3 colores coincidan
    // Pero en realidad, queremos coincidencias más sofisticadas
    // Por ahora, si tenemos 5 números recientes, buscamos si el patrón del número
    // más reciente podría aplicarse
    
    // Simplificado: para cada número en los últimos 5, ver si su patrón coincide
    // con la secuencia
    if (JSON.stringify(patron) === JSON.stringify(coloresUltimos)) {
      // Coincidencia perfecta de 5 colores
      matches.push({ id: numPat, expected: patron[2] }); // etapa E
    }
  }

  // Si no hay coincidencias exactas, buscar patrones que coincidan con ABCD
  if (matches.length === 0) {
    for (const [numPat, patron] of Object.entries(patronColores)) {
      // Comparar primeros 4 elementos del patrón con ABCD
      // NOTA: patronColores solo tiene 3 elementos [C,D,E]
      // Así que hacemos una búsqueda alternativa
      // Tomamos los últimos 4 números y sus colores
      if (last5.length >= 4) {
        const last4Colores = coloresUltimos.slice(-4);
        const last4Nums = last5.slice(-4);
        // Buscar un patrón que empiece con estos 4 colores
        if (patron.length >= 3) {
          // Comparamos: nuestros últimos 4 colores con el patrón (que solo tiene 3)
          // Por simplificación, si el penúltimo y antepenúltimo coinciden
          if (last4Colores.length >= 2 && patron[0] === last4Colores[-2] && patron[1] === last4Colores[-1]) {
            matches.push({ id: numPat, expected: patron[2] });
          }
        }
      }
    }
  }

  const candidates = Array.from(new Set(matches.map(m => m.expected)));
  return { match: matches.length > 0, patterns: matches, nextColorCandidates: candidates };
}

function predictParityFromPatterns() {
  const last5 = state.historialNumeros.slice(-5);
  if (last5.length < 5) return null;
  
  // Convertir últimos 5 números a paridad
  const paridadesUltimos = last5.map(n => (n === 0 || n % 2 === 0) ? 'par' : 'impar');
  
  // No tenemos un mapeo de patrones de paridad en la estructura de datos actual
  // Por simplicidad, devolvemos análisis basado en tendencia
  const ultimasParidades = paridadesUltimos.slice(-4);
  const conteo = { par: 0, impar: 0 };
  
  for (const p of ultimasParidades) {
    conteo[p]++;
  }
  
  // Predicción simple: lo que más ha salido
  const predicha = conteo.par >= conteo.impar ? 'par' : 'impar';
  return [predicha];
}

function computeRecommendedBet() {
  if (!state.usarMartingala) {
    const monto = state.apuestaActual || state.config?.apuesta || 1000;
    return { monto, razon: 'Martingala no activa', nivel: null };
  }
  
  const monto = state.apuestaActual || state.valorApuestaBase || 1000;
  let razon = state.modoMartingala === 2 ? 'Martingala escalonada' : 'Martingala (conteo)';
  let nivel = null;
  
  if (state.modoMartingala === 2) {
    nivel = state.nivelMartingala;
  }
  
  return { monto, razon, nivel };
}

/* ----------------------------
   Update info panel (UI)
   ---------------------------- */
function updateInfoPanel(lastNumero, resultado_patron_text) {
  const patronTextEl = qs('#patron-text');
  const predColorEl = qs('#pred-color-text');
  const predParEl = qs('#pred-par-text');
  const apuestaEl = qs('#apuesta-text');
  const accionEl = qs('#accion-text');
  const panel = qs('#info-rapida');

  if (patronTextEl) {
    let estadoPat = 'Sin actividad';
    if (state.patronActivo) {
      estadoPat = `Activo — etapa ${String.fromCharCode(67 + state.etapaActual)} (esperando ${state.patronActual[state.etapaActual] || '-'})`;
    }
    patronTextEl.textContent = estadoPat;
  }

  const colorPred = predictColorFromPatterns();
  if (predColorEl) {
    if (colorPred.match) {
      predColorEl.textContent = colorPred.nextColorCandidates.join(' / ');
      predColorEl.title = colorPred.patterns.map(p => `Patrón ${p.id} → ${p.expected}`).join('; ');
    } else {
      predColorEl.textContent = 'No detectado';
      predColorEl.title = '';
    }
  }

  const parPred = predictParityFromPatterns();
  if (predParEl) {
    if (parPred && parPred.length) predParEl.textContent = parPred.join(' / ');
    else predParEl.textContent = 'No detectado';
  }

  const rec = computeRecommendedBet();
  if (apuestaEl) apuestaEl.textContent = `$${rec.monto} (${rec.razon}${rec.nivel !== null ? ' - nivel ' + rec.nivel : ''})`;

  // Acción sugerida (heurística simple)
  let accion = 'Sin sugerencia clara';
  if (state.patronActivo && state.patronActual && state.etapaActual < state.patronActual.length) {
    const esperado = state.patronActual[state.etapaActual];
    accion = `Si vas a apostar: considerar apostar ${esperado.toUpperCase()} según patrón`;
  } else if (colorPred.match && colorPred.nextColorCandidates.length === 1) {
    accion = `Predicción única: apostar ${colorPred.nextColorCandidates[0].toUpperCase()}`;
  } else if (parPred && parPred.length === 1) {
    accion = `Predicción paridad: apostar a ${parPred[0].toUpperCase()}`;
  } else {
    accion = 'No apostar (alto riesgo)';
  }
  if (accionEl) accionEl.textContent = accion;

  // Micro-feedback visual
  if (panel) {
    if (accion.startsWith('Si vas a apostar') || accion.startsWith('Predicción única')) {
      panel.style.borderLeft = '4px solid var(--accent)';
    } else {
      panel.style.borderLeft = '4px solid rgba(255,255,255,0.03)';
    }

    // Asegúrate de que el panel tenga la clase base
    panel.classList.add('info-cajota');
    // añadir clase de recomendación cuando la acción sea positiva
    if (accion && (accion.startsWith('Si vas a apostar') || accion.startsWith('Predicción única'))) {
      panel.classList.add('reco-strong');
    } else {
      panel.classList.remove('reco-strong');
    }

    // Trigger flash animation: añade la clase y la quita después
    panel.classList.remove('flash');
    // Fuerza reflow para reiniciar la animación
    void panel.offsetWidth;
    panel.classList.add('flash');
    setTimeout(() => panel.classList.remove('flash'), 700);
  }
}

/* ----------------------------
   Render historial table (simple)
   ---------------------------- */
function renderHistorialTable() {
  // Vaciar y volver a poblar con últimas 30 entradas
  const tbody = qs('#historial-table tbody');
  if (!tbody) return;
  tbody.innerHTML = '';
  const last = state.historialNumeros.slice(-30);
  for (const n of last) {
    const color = ruletaColores[String(n)] || 'desconocido';
    pushHistorialRow(n, color, 'Cargado desde storage');
  }
}

/* ----------------------------
   Helpers: Enter handler y init
   ---------------------------- */
function attachEnterHandler() {
  const inputNumero = qs('#input-numero');
  const btnEnviar = qs('#btn-enviar-numero');
  if (!inputNumero || !btnEnviar) return;
  inputNumero.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      btnEnviar.click();
    }
  });
}

function init() {
  // Restaurar configuración en selects (si aplica)
  if (state.config && Object.keys(state.config).length) {
    const cfg = state.config;
    if (cfg.oponente && qs('#select-oponente')) qs('#select-oponente').value = cfg.oponente;
    if (cfg.ruleta && qs('#select-ruleta')) qs('#select-ruleta').value = cfg.ruleta;
    if (cfg.simulacion && qs('#select-simulacion')) {
      qs('#select-simulacion').value = cfg.simulacion;
      // Si hay simulación guardada, restaurarla
      state.usarMartingala = cfg.simulacion !== 'sin';
      state.modoMartingala = cfg.simulacion === 'conteo' ? 1 : (cfg.simulacion === 'escalonada' ? 2 : 0);
    }
    if (cfg.apuesta && qs('#select-apuesta')) {
      qs('#select-apuesta').value = cfg.apuesta;
      state.valorApuestaBase = cfg.apuesta;
      state.apuestaActual = cfg.apuesta;
    }
  }

  // Botones volver
  qsa('[id^="btn-volver"]').forEach(b => b.addEventListener('click', () => mostrarSeccion('ruleta-menu')));

  // Attach Enter key handler para input de número
  attachEnterHandler();

  // Render iniciales
  renderInlineHistory();
  renderChartAndTotals();
  renderTopList();

  // Poblar tabla si hay historial
  renderHistorialTable();

  console.log('Aplicación iniciada. Estado:', state);
}

init();

/* ----------------------------
   Fin main.js
   ---------------------------- */
