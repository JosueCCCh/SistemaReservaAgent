import React, { useState } from 'react';
import type { Metrica } from '../../api/client';

/**
 * Gráficas en SVG puro + Tailwind: sin librerías externas, responsive por viewBox
 * y con la paleta institucional (esmeralda / teal) del dashboard.
 */

const PALETA = [
  '#059669', // emerald-600
  '#14b8a6', // teal-500
  '#0891b2', // cyan-600
  '#f59e0b', // amber-500
  '#6366f1', // indigo-500
  '#f43f5e', // rose-500
  '#84cc16', // lime-500
  '#0ea5e9', // sky-500
];

const nf = new Intl.NumberFormat('es-PE', { maximumFractionDigits: 1 });
const formato = (v: number) => nf.format(v);

const W = 480;
const H = 272;
const PAD = { top: 18, right: 14, bottom: 66, left: 54 };
const PLOT_W = W - PAD.left - PAD.right;
const PLOT_H = H - PAD.top - PAD.bottom;

/** Ancho aproximado de un carácter a 11px en la tipografía del dashboard */
const PX_POR_CARACTER = 6;
/** Altura que necesita un rótulo rotado por debajo de su línea base */
const FACTOR_ROTACION = 0.5; // sin(30°)

function redondearArriba(v: number): number {
  const abs = Math.abs(v) || 1;
  const exp = Math.pow(10, Math.floor(Math.log10(abs)));
  const f = abs / exp;
  const paso = f <= 1 ? 1 : f <= 2 ? 2 : f <= 2.5 ? 2.5 : f <= 5 ? 5 : 10;
  return paso * exp;
}

function escala(valores: number[]) {
  const maxRaw = Math.max(...valores, 0);
  const minRaw = Math.min(...valores, 0);
  const max = maxRaw === 0 ? 1 : redondearArriba(maxRaw);
  const min = minRaw < 0 ? -redondearArriba(minRaw) : 0;
  return { min, max: max === min ? max + 1 : max };
}

/** Reparte un rótulo largo en varios renglones respetando las palabras */
function partirEnLineas(texto: string, maxChars: number, maxLineas = 3): string[] {
  const palabras = String(texto).split(/\s+/).filter(Boolean);
  const lineas: string[] = [];
  let actual = '';

  for (const palabra of palabras) {
    const candidata = actual ? `${actual} ${palabra}` : palabra;
    if (candidata.length <= maxChars) {
      actual = candidata;
      continue;
    }
    if (actual) lineas.push(actual);
    actual = palabra.length > maxChars ? `${palabra.slice(0, maxChars - 1)}…` : palabra;
  }
  if (actual) lineas.push(actual);

  if (lineas.length > maxLineas) {
    const visibles = lineas.slice(0, maxLineas);
    const ultima = visibles[maxLineas - 1];
    visibles[maxLineas - 1] =
      ultima.length > maxChars ? `${ultima.slice(0, maxChars - 1)}…` : `${ultima}…`;
    return visibles;
  }
  return lineas;
}

interface GraficoProps {
  metrica: Metrica;
}

export const Grafico: React.FC<GraficoProps> = ({ metrica }) => {
  const { tipo, etiquetas, valores, unidad } = metrica;
  const [activa, setActiva] = useState<number | null>(null);

  if (!Array.isArray(valores) || valores.length === 0) {
    return (
      <p className="text-xs text-slate-400 text-center py-10">
        Esta métrica no tiene datos que mostrar.
      </p>
    );
  }

  if (tipo === 'kpi') {
    const valor = valores[0];
    return (
      <div className="rounded-2xl bg-gradient-to-br from-emerald-700 via-emerald-600 to-teal-700 p-6 text-white text-center shadow-inner">
        <p className="text-[11px] font-semibold uppercase tracking-widest text-emerald-200/90">
          {etiquetas[0] || 'Indicador'}
        </p>
        <p className="mt-2 text-5xl font-black tracking-tight tabular-nums leading-none">
          {formato(valor)}
        </p>
        {unidad && (
          <p className="mt-3 text-xs font-semibold text-emerald-100/90 uppercase tracking-wider">
            {unidad}
          </p>
        )}
      </div>
    );
  }

  if (tipo === 'dona') {
    const total = valores.reduce((a, b) => a + (b > 0 ? b : 0), 0) || 1;
    const r = 72;
    const cx = 100;
    const cy = 100;
    const grosor = 30;

    return (
      <div className="flex flex-col sm:flex-row items-center gap-5">
        <svg
          viewBox="0 0 200 200"
          className="w-40 h-40 shrink-0 mx-auto sm:mx-0"
          role="img"
          aria-label={`${metrica.titulo}: gráfica de dona`}
        >
          <title>{metrica.titulo}</title>
          <circle
            cx={cx}
            cy={cy}
            r={r}
            fill="none"
            stroke="#e2e8f0"
            strokeWidth={grosor}
          />
          {valores.map((v, i) => {
            const fraccion = v > 0 ? (v / total) * 100 : 0;
            const yaAcumulado = valores
              .slice(0, i)
              .reduce((a, b) => a + (b > 0 ? b : 0), 0);
            const offset = -((yaAcumulado / total) * 100);
            return (
              <circle
                key={i}
                cx={cx}
                cy={cy}
                r={r}
                fill="none"
                stroke={PALETA[i % PALETA.length]}
                strokeWidth={activa === i ? grosor + 6 : grosor}
                pathLength={100}
                strokeDasharray={`${fraccion} ${100 - fraccion}`}
                strokeDashoffset={offset}
                transform={`rotate(-90 ${cx} ${cy})`}
                className="mx-arc cursor-pointer"
                style={{ animationDelay: `${i * 90}ms` }}
                onMouseEnter={() => setActiva(i)}
                onMouseLeave={() => setActiva(null)}
              >
                <title>{`${etiquetas[i]}: ${formato(v)} (${fraccion.toFixed(1)}%)`}</title>
              </circle>
            );
          })}
          <text
            x={cx}
            y={cy - 4}
            textAnchor="middle"
            className="fill-slate-900 font-black"
            style={{ fontSize: 26 }}
          >
            {formato(total)}
          </text>
          <text
            x={cx}
            y={cy + 18}
            textAnchor="middle"
            className="fill-slate-400 font-semibold uppercase"
            style={{ fontSize: 9, letterSpacing: '0.08em' }}
          >
            {unidad || 'total'}
          </text>
        </svg>

        <ul className="flex-1 w-full space-y-1.5">
          {etiquetas.map((e, i) => {
            const pct = ((valores[i] > 0 ? valores[i] : 0) / total) * 100;
            return (
              <li
                key={i}
                className={`flex items-center gap-2 text-xs rounded-lg px-2 py-1.5 transition-colors ${
                  activa === i ? 'bg-slate-100' : ''
                }`}
              >
                <span
                  className="w-2.5 h-2.5 rounded-sm shrink-0"
                  style={{ background: PALETA[i % PALETA.length] }}
                />
                <span className="flex-1 truncate text-slate-600">{e}</span>
                <span className="font-bold text-slate-800 tabular-nums">
                  {formato(valores[i])}
                </span>
                <span className="text-slate-400 tabular-nums w-12 text-right">
                  {pct.toFixed(0)}%
                </span>
              </li>
            );
          })}
        </ul>
      </div>
    );
  }

  // ------------------------------------------------------- barras y línea
  const { min, max } = escala(valores);
  const yPara = (v: number) => PAD.top + PLOT_H - ((v - min) / (max - min)) * PLOT_H;
  const ticks = [0, 1, 2, 3, 4].map((i) => min + ((max - min) * i) / 4);
  const n = valores.length;
  const slot = PLOT_W / n;
  /** Cuántos caracteres caben en un rótulo horizontal */
  const maxCharsPorLinea = Math.max(4, Math.floor((slot - 6) / PX_POR_CARACTER));
  const etiquetaMasLarga = Math.max(...etiquetas.map((e) => e.length));
  /** Con pocas categorías el nombre se parte en 2-3 renglones; con muchas se rotan */
  const rotar = etiquetaMasLarga > maxCharsPorLinea && n > 6;
  const cadaCuanto = rotar && n > 12 ? 2 : !rotar && n > 20 ? 2 : 1;
  const maxCharsRotado = Math.min(
    16,
    Math.floor((PAD.bottom - 18) / (FACTOR_ROTACION * PX_POR_CARACTER))
  );
  const yEtiquetas = H - PAD.bottom + 16;
  const y0 = yPara(Math.max(min, Math.min(0, max)));
  const color = tipo === 'linea' ? '#14b8a6' : '#059669';

  const puntos = valores.map((v, i) => {
    const x = PAD.left + slot * (i + 0.5);
    return { x, y: yPara(v), v, etiqueta: etiquetas[i], i };
  });

  return (
    <svg
      viewBox={`0 0 ${W} ${H}`}
      className="w-full h-auto"
      role="img"
      aria-label={`${metrica.titulo}: ${
        tipo === 'barras' ? 'gráfica de barras' : 'gráfica de líneas'
      } sobre ${etiquetas.length} categorías`}
    >
      <title>{metrica.titulo}</title>

      {/* Rejilla y eje Y */}
      {ticks.map((t, i) => {
        const y = yPara(t);
        return (
          <g key={i}>
            <line
              x1={PAD.left}
              x2={W - PAD.right}
              y1={y}
              y2={y}
              stroke={i === 0 ? '#cbd5e1' : '#eef2f6'}
              strokeWidth={i === 0 ? 1.25 : 1}
            />
            <text
              x={PAD.left - 8}
              y={y + 4}
              textAnchor="end"
              className="fill-slate-400 font-medium"
              style={{ fontSize: 11 }}
            >
              {formato(t)}
            </text>
          </g>
        );
      })}

      {/* Barras */}
      {tipo === 'barras' &&
        puntos.map((p, i) => {
          const alto = Math.abs(y0 - p.y);
          const arriba = Math.min(y0, p.y);
          const ancho = Math.min(slot * 0.6, 54);
          const x = p.x - ancho / 2;
          const relleno = activa === i ? '#047857' : color;
          return (
            <g key={i}>
              <rect
                x={x}
                y={arriba}
                width={ancho}
                height={Math.max(alto, 1)}
                rx={5}
                fill={relleno}
                className="mx-grow"
                style={{ animationDelay: `${i * 45}ms` }}
                onMouseEnter={() => setActiva(i)}
                onMouseLeave={() => setActiva(null)}
              >
                <title>{`${p.etiqueta}: ${formato(p.v)}${unidad ? ` ${unidad}` : ''}`}</title>
              </rect>
              {activa === i && (
                <text
                  x={p.x}
                  y={arriba - 7}
                  textAnchor="middle"
                  className="fill-slate-800 font-bold"
                  style={{ fontSize: 12 }}
                >
                  {formato(p.v)}
                </text>
              )}
            </g>
          );
        })}

      {/* Línea + área */}
      {tipo === 'linea' && (
        <>
          <defs>
            <linearGradient id={`area-${metrica.id}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={color} stopOpacity="0.35" />
              <stop offset="100%" stopColor={color} stopOpacity="0.02" />
            </linearGradient>
          </defs>
          <polygon
            points={`${puntos[0].x},${y0} ${puntos.map((p) => `${p.x},${p.y}`).join(' ')} ${
              puntos[puntos.length - 1].x
            },${y0}`}
            fill={`url(#area-${metrica.id})`}
            className="mx-fade"
          />
          <polyline
            points={puntos.map((p) => `${p.x},${p.y}`).join(' ')}
            fill="none"
            stroke={color}
            strokeWidth={3}
            strokeLinecap="round"
            strokeLinejoin="round"
            pathLength={1}
            className="mx-draw"
          />
          {puntos.map((p, i) => (
            <g key={i}>
              <circle
                cx={p.x}
                cy={p.y}
                r={activa === i ? 7 : 4.5}
                fill="#fff"
                stroke={color}
                strokeWidth={3}
                className="mx-pop"
                style={{ animationDelay: `${500 + i * 60}ms` }}
                onMouseEnter={() => setActiva(i)}
                onMouseLeave={() => setActiva(null)}
              >
                <title>{`${p.etiqueta}: ${formato(p.v)}${unidad ? ` ${unidad}` : ''}`}</title>
              </circle>
              {activa === i && (
                <text
                  x={p.x}
                  y={p.y - 13}
                  textAnchor="middle"
                  className="fill-slate-800 font-bold"
                  style={{ fontSize: 12 }}
                >
                  {formato(p.v)}
                </text>
              )}
            </g>
          ))}
        </>
      )}

      {/* Etiquetas del eje X */}
      {puntos.map((p, i) => {
        if (i % cadaCuanto !== 0) return null;

        // Series densas: rótulo rotado y recortado para que no se salga del lienzo
        if (rotar) {
          const texto =
            p.etiqueta.length > maxCharsRotado
              ? `${p.etiqueta.slice(0, maxCharsRotado - 1)}…`
              : p.etiqueta;
          return (
            <text
              key={`x-${i}`}
              x={p.x}
              y={yEtiquetas}
              textAnchor="end"
              transform={`rotate(-30 ${p.x} ${yEtiquetas})`}
              className="fill-slate-500 font-medium"
              style={{ fontSize: 11 }}
            >
              {texto}
            </text>
          );
        }

        // Pocas categorías: el nombre completo repartido en hasta 3 renglones
        const lineas = partirEnLineas(p.etiqueta, maxCharsPorLinea, 3);
        return (
          <text
            key={`x-${i}`}
            x={p.x}
            y={yEtiquetas}
            textAnchor="middle"
            className="fill-slate-500 font-medium"
            style={{ fontSize: lineas.length > 1 ? 10 : 11 }}
          >
            {lineas.map((linea, j) => (
              <tspan key={j} x={p.x} dy={j === 0 ? 0 : 11}>
                {linea}
              </tspan>
            ))}
          </text>
        );
      })}

      {/* Unidad: fuera del eje Y para que no se encime con los números */}
      {unidad && (
        <text
          x={PAD.left}
          y={PAD.top - 6}
          textAnchor="start"
          className="fill-slate-400 font-semibold uppercase"
          style={{ fontSize: 9, letterSpacing: '0.1em' }}
        >
          {unidad}
        </text>
      )}
    </svg>
  );
};

/** Tabla de datos: respaldo accesible y lectura numérica exacta. */
export const TablaDatos: React.FC<{ metrica: Metrica }> = ({ metrica }) => (
  <details className="mt-3 group">
    <summary className="cursor-pointer text-[11px] font-semibold text-slate-400 hover:text-emerald-700 select-none list-none flex items-center gap-1.5">
      <span className="transition-transform group-open:rotate-90">▸</span>
      Ver datos en tabla
    </summary>
    <div className="mt-2 max-h-40 overflow-y-auto rounded-lg border border-slate-200/80">
      <table className="w-full text-xs">
        <thead className="bg-slate-50 text-slate-500 sticky top-0">
          <tr>
            <th className="text-left font-semibold px-3 py-1.5">Concepto</th>
            <th className="text-right font-semibold px-3 py-1.5">Valor</th>
          </tr>
        </thead>
        <tbody>
          {metrica.etiquetas.map((e, i) => (
            <tr key={i} className="border-t border-slate-100">
              <td className="px-3 py-1.5 text-slate-600">{e}</td>
              <td className="px-3 py-1.5 text-right font-semibold text-slate-800 tabular-nums">
                {formato(metrica.valores[i] ?? 0)}
                {metrica.unidad ? ` ${metrica.unidad}` : ''}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  </details>
);

export default Grafico;
