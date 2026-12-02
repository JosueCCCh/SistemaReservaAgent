/**
 * Verificación temporal: renderiza <Grafico/> con SSR y comprueba que ningún
 * texto se salga del viewBox ni se encime la unidad con las escalas del eje Y.
 *  node tools/verificar-graficas.mjs
 */
import { writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from '../client/node_modules/vite/dist/node/index.js';

const aqui = dirname(fileURLToPath(import.meta.url));
// React y react-dom en CJS se cargan con require (misma instancia que usa vite)
const requireDesdeClient = createRequire(resolve(aqui, '../client/package.json'));
const React = requireDesdeClient('react');
const { renderToStaticMarkup } = requireDesdeClient('react-dom/server');

const server = await createServer({
  root: resolve(aqui, '../client'),
  server: { middlewareMode: true, hmr: false },
  appType: 'custom',
  logLevel: 'error',
});

const { Grafico } = await server.ssrLoadModule('/src/components/charts/Grafico.tsx');

const W = 480;
const H = 272;
const PAD = { top: 18, right: 14, bottom: 66, left: 54 };

const muestras = [
  {
    id: 'barras-labs',
    titulo: 'Reservas por laboratorio',
    subtitulo: 'Últimos 30 días',
    tipo: 'barras',
    etiquetas: [
      'Circuitos y Dispositivos',
      'Laboratorio de Telecomunicaciones',
      'Sistemas Digitales',
      'CIM',
      'Metal Mecánica',
    ],
    valores: [12, 7, 9, 3, 1],
    descripcion: 'Circuitos concentra más reservas.',
    unidad: 'horas',
    creada_en: '2026-12-01T10:00:00',
    creada_por: 'agente',
  },
  {
    id: 'barras-dias',
    titulo: 'Reservas por día',
    tipo: 'barras',
    etiquetas: Array.from({ length: 16 }, (_, i) => `${String(i + 1).padStart(2, '0')}/12`),
    valores: [3, 5, 2, 8, 6, 1, 4, 7, 9, 2, 3, 6, 5, 4, 8, 2],
    descripcion: 'Picos a mitad de mes.',
    unidad: 'reservas',
    creada_en: '2026-12-01T10:00:00',
    creada_por: 'agente',
  },
  {
    id: 'linea-horas',
    titulo: 'Horas libres por fecha',
    tipo: 'linea',
    etiquetas: ['01/12', '02/12', '03/12', '04/12', '05/12'],
    valores: [14.5, 12, 9.5, 16, 11.5],
    descripcion: 'El viernes tiene más horas libres.',
    unidad: 'horas',
    creada_en: '2026-12-01T10:00:00',
    creada_por: 'agente',
  },
  {
    id: 'dona-estados',
    titulo: 'Equipos por estado',
    tipo: 'dona',
    etiquetas: ['Operativo', 'Mantenimiento', 'Baja'],
    valores: [42, 6, 3],
    descripcion: 'La mayoría opera bien.',
    unidad: 'equipos',
    creada_en: '2026-12-01T10:00:00',
    creada_por: 'agente',
  },
  {
    id: 'kpi-total',
    titulo: 'Total de equipos',
    tipo: 'kpi',
    etiquetas: ['Inventario'],
    valores: [51],
    descripcion: 'Inventario total.',
    unidad: 'equipos',
    creada_en: '2026-12-01T10:00:00',
    creada_por: 'agente',
  },
];

const secciones = muestras.map(
  (m) => `
  <section style="width:460px;margin:24px auto;font-family:system-ui">
    <h3 style="font-size:14px;margin:0 0 8px">${m.titulo} <small style="color:#94a3b8">(${m.tipo})</small></h3>
    <div style="background:#fff;border:1px solid #e2e8f0;border-radius:16px;padding:16px">
      ${renderToStaticMarkup(React.createElement(Grafico, { metrica: m }))}
    </div>
  </section>`
);

writeFileSync(
  resolve(aqui, '../.impeccable/live/verificacion-graficas.html'),
  `<!doctype html><meta charset="utf-8"><title>Verificación gráficas</title>
   <style>body{background:#f8fafc}</style>${secciones.join('')}`
);

// ---------------------------------------------------------- comprobaciones
function analizar(muestra, markup) {
  const problemas = [];
  const etiquetas = [...markup.matchAll(/<text\b([^>]*)>([\s\S]*?)<\/text>/g)];

  for (const [, attrs, cuerpo] of etiquetas) {
    const x = Number(/x="(-?[\d.]+)"/.exec(attrs)?.[1] ?? 0);
    const y = Number(/y="(-?[\d.]+)"/.exec(attrs)?.[1] ?? 0);
    const fuente = Number(/font-size:\s*([\d.]+)/.exec(attrs)?.[1] ?? 11);
    const ancla = /text-anchor="(\w+)"/.exec(attrs)?.[1] ?? 'start';
    const texto = cuerpo.replace(/<[^>]+>/g, '').trim();
    if (!texto) continue;

    const ancho = texto.length * (fuente * 0.55);
    const izq = ancla === 'end' ? x - ancho : ancla === 'middle' ? x - ancho / 2 : x;
    const der = izq + ancho;

    if (y > H || y < 0) problemas.push(`"${texto}" se sale en Y (y=${y}, H=${H})`);
    if (izq < -1) problemas.push(`"${texto}" se sale a la izquierda (x=${Math.round(izq)})`);
    if (der > W + 1) problemas.push(`"${texto}" se sale a la derecha (x=${Math.round(der)}, W=${W})`);
  }

  // Unidad vs números del eje Y: no deben solaparse en X
  const unidad = etiquetas.find(([, a, c]) => /uppercase/.test(a) && c.trim());
  const ticks = etiquetas.filter(([, a, c]) => /text-anchor="end"/.test(a) && c.trim());
  if (unidad && ticks.length) {
    const ux = Number(/x="(-?[\d.]+)"/.exec(unidad[1])[1]);
    const uy = Number(/y="(-?[\d.]+)"/.exec(unidad[1])[1]);
    const uTexto = unidad[2].replace(/<[^>]+>/g, '').trim();
    const uIzq = ux;
    const uDer = uIzq + uTexto.length * 6;
    for (const [, a, c] of ticks) {
      const tx = Number(/x="(-?[\d.]+)"/.exec(a)[1]);
      const ty = Number(/y="(-?[\d.]+)"/.exec(a)[1]);
      const tTexto = c.replace(/<[^>]+>/g, '').trim();
      const tIzq = tx - tTexto.length * 6;
      const tDer = tx;
      const solapaX = uIzq < tDer && tIzq < uDer;
      const solapaY = Math.abs(uy - ty) < 14;
      if (solapaX && solapaY) {
        problemas.push(`La unidad "${uTexto}" se encima con el número "${tTexto}" del eje Y`);
      }
    }
  }

  // Eje X: con pocas categorías el nombre debe salir completo (aunque sean 2-3 renglones)
  const yEjeX = H - 66 + 16; // misma fórmula que usa el componente
  const renglonesPorX = new Map();
  for (const [, attrs, cuerpo] of etiquetas) {
    const y = Number(/y="(-?[\d.]+)"/.exec(attrs)?.[1] ?? 0);
    if (y < yEjeX - 2) continue;
    const x = /x="(-?[\d.]+)"/.exec(attrs)?.[1];
    const texto = cuerpo
      .replace(/<\/tspan>/g, ' ')
      .replace(/<[^>]+>/g, '')
      .replace(/\s+/g, ' ')
      .trim();
    renglonesPorX.set(x, (renglonesPorX.get(x) || '') + texto);
  }

  if (muestra.tipo !== 'dona' && muestra.tipo !== 'kpi' && muestra.etiquetas.length <= 6) {
    for (const nombre of muestra.etiquetas) {
      const visible = [...renglonesPorX.values()].find(
        (v) => v === nombre || (v.endsWith('…') && nombre.startsWith(v.slice(0, -1)))
      );
      if (!visible) {
        const cortado = [...renglonesPorX.values()].find((v) => nombre.startsWith(v.slice(0, 6)));
        problemas.push(
          `El rótulo del eje X "${nombre}" no sale completo (se ve: "${cortado || 'nada'}")`
        );
      }
    }
  }

  return problemas;
}

let fallos = 0;
for (const m of muestras) {
  const markup = renderToStaticMarkup(React.createElement(Grafico, { metrica: m }));
  const problemas = analizar(m, markup);
  if (problemas.length) {
    fallos += problemas.length;
    console.log(`✗ ${m.tipo} · ${m.titulo}`);
    problemas.forEach((p) => console.log(`    - ${p}`));
  } else {
    console.log(`✓ ${m.tipo} · ${m.titulo}`);
  }
}

await server.close();
console.log(fallos ? `\n${fallos} problema(s)` : '\nSin problemas de geometría');
process.exit(fallos ? 1 : 0);
