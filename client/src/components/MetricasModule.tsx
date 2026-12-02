import React from 'react';
import {
  BarChart3,
  LineChart,
  PieChart,
  Gauge,
  Trash2,
  RefreshCw,
  Sparkles,
  BarChartBig,
} from 'lucide-react';
import type { GraficoTipo, Metrica } from '../api/client';
import { Grafico, TablaDatos } from './charts/Grafico';

const ESTILO_TIPO: Record<
  GraficoTipo,
  { etiqueta: string; icon: React.ElementType; chip: string; icono: string }
> = {
  barras: {
    etiqueta: 'Barras',
    icon: BarChart3,
    chip: 'bg-emerald-50 text-emerald-800 border-emerald-200',
    icono: 'bg-emerald-100 text-emerald-700',
  },
  linea: {
    etiqueta: 'Línea',
    icon: LineChart,
    chip: 'bg-teal-50 text-teal-800 border-teal-200',
    icono: 'bg-teal-100 text-teal-700',
  },
  dona: {
    etiqueta: 'Dona',
    icon: PieChart,
    chip: 'bg-cyan-50 text-cyan-800 border-cyan-200',
    icono: 'bg-cyan-100 text-cyan-700',
  },
  kpi: {
    etiqueta: 'KPI',
    icon: Gauge,
    chip: 'bg-amber-50 text-amber-800 border-amber-200',
    icono: 'bg-amber-100 text-amber-700',
  },
};

const horaDe = (iso: string) => (iso && iso.length >= 16 ? iso.slice(11, 16) : '');

interface MetricasModuleProps {
  metricas: Metrica[];
  cargando: boolean;
  recienCreada: string | null;
  onEliminar: (id: string) => void;
  onRefrescar: () => void;
  onPedirAlAgente: () => void;
}

export const MetricasModule: React.FC<MetricasModuleProps> = ({
  metricas,
  cargando,
  recienCreada,
  onEliminar,
  onRefrescar,
  onPedirAlAgente,
}) => {
  return (
    <div className="space-y-6 animate-in fade-in duration-200">
      {/* Encabezado */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-slate-900 tracking-tight flex items-center gap-2.5">
            <span className="p-2 rounded-xl bg-emerald-100 text-emerald-700 border border-emerald-200">
              <BarChartBig size={20} />
            </span>
            Métricas del Asistente IA
          </h2>
          <p className="text-sm text-slate-500 mt-1">
            Gráficos e indicadores construidos por el agente en esta sesión. Desaparecen al salir del
            sistema.
          </p>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          <span className="text-xs font-semibold px-3 py-1.5 rounded-xl bg-white border border-slate-200 text-slate-600 shadow-xs tabular-nums">
            {metricas.length} {metricas.length === 1 ? 'gráfica' : 'gráficas'}
          </span>
          <button
            type="button"
            onClick={onRefrescar}
            disabled={cargando}
            title="Actualizar"
            className="p-2.5 rounded-xl bg-white border border-slate-200 text-slate-500 hover:text-emerald-700 hover:border-emerald-300 shadow-xs transition-all disabled:opacity-50"
          >
            <RefreshCw size={15} className={cargando ? 'animate-spin' : ''} />
          </button>
        </div>
      </div>

      {/* Estado vacío */}
      {metricas.length === 0 && !cargando && (
        <div className="bg-white rounded-2xl border border-dashed border-slate-300 p-10 sm:p-14 text-center">
          <div className="w-16 h-16 mx-auto rounded-2xl bg-gradient-to-br from-emerald-50 to-teal-50 border border-emerald-200 flex items-center justify-center text-emerald-600">
            <BarChart3 size={30} />
          </div>
          <h3 className="mt-5 text-lg font-bold text-slate-800">
            Todavía no hay métricas en esta sesión
          </h3>
          <p className="mt-2 text-sm text-slate-500 max-w-md mx-auto leading-relaxed">
            Pídele al asistente que grafique los datos del sistema, por ejemplo:{' '}
            <span className="font-semibold text-emerald-700">
              «gráficame las reservas por laboratorio de este mes»
            </span>{' '}
            o{' '}
            <span className="font-semibold text-emerald-700">
              «un KPI con el total de equipos operativos»
            </span>
            . Él decide cómo mostrarlo.
          </p>
          <button
            type="button"
            onClick={onPedirAlAgente}
            className="mt-6 inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white font-semibold text-sm shadow-md shadow-emerald-700/20 transition-all active:scale-95"
          >
            <Sparkles size={16} />
            Pedirle una métrica al asistente
          </button>
        </div>
      )}

      {/* Cargando */}
      {cargando && metricas.length === 0 && (
        <div className="bg-white rounded-2xl border border-slate-200 p-14 flex flex-col items-center gap-3">
          <div className="w-2.5 h-2.5 rounded-full bg-emerald-600 animate-bounce" />
          <div className="w-2.5 h-2.5 rounded-full bg-emerald-600 animate-bounce [animation-delay:0.2s]" />
          <div className="w-2.5 h-2.5 rounded-full bg-emerald-600 animate-bounce [animation-delay:0.4s]" />
          <p className="text-xs text-slate-400 font-medium">Cargando métricas de la sesión...</p>
        </div>
      )}

      {/* Grid de gráficas */}
      {metricas.length > 0 && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {metricas.map((m) => {
            const estilo = ESTILO_TIPO[m.tipo] ?? ESTILO_TIPO.barras;
            const Icon = estilo.icon;
            const nueva = recienCreada === m.id;
            return (
              <article
                key={m.id}
                className={`bg-white rounded-2xl border p-6 flex flex-col gap-4 transition-all duration-300 hover:shadow-lg ${
                  nueva
                    ? 'border-emerald-400 shadow-md shadow-emerald-500/20 ring-2 ring-emerald-200'
                    : 'border-slate-200/80 shadow-xs'
                }`}
              >
                <header className="flex items-start justify-between gap-3">
                  <div className="min-w-0">
                    <div className="flex items-center gap-2 flex-wrap">
                      <span
                        className={`inline-flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-md border ${estilo.chip}`}
                      >
                        <Icon size={12} />
                        {estilo.etiqueta}
                      </span>
                      {nueva && (
                        <span className="inline-flex items-center gap-1 text-[11px] font-bold px-2 py-0.5 rounded-md bg-emerald-600 text-white">
                          Nueva
                        </span>
                      )}
                    </div>
                    <h3 className="mt-2 text-base font-bold text-slate-900 leading-snug truncate">
                      {m.titulo}
                    </h3>
                    {m.subtitulo && (
                      <p className="text-xs text-slate-500 mt-0.5">{m.subtitulo}</p>
                    )}
                  </div>

                  <button
                    type="button"
                    onClick={() => onEliminar(m.id)}
                    title="Eliminar esta métrica"
                    className="p-2 rounded-lg text-slate-300 hover:text-rose-600 hover:bg-rose-50 transition-colors shrink-0"
                  >
                    <Trash2 size={15} />
                  </button>
                </header>

                <div className="min-h-[180px] flex items-center">
                  <div className="w-full">
                    <Grafico metrica={m} />
                    {m.tipo !== 'kpi' && <TablaDatos metrica={m} />}
                  </div>
                </div>

                {m.descripcion && (
                  <p className="text-xs text-slate-600 leading-relaxed border-l-2 border-emerald-200 pl-3">
                    {m.descripcion}
                  </p>
                )}

                <footer className="flex items-center gap-2 pt-3 border-t border-slate-100 text-[11px] text-slate-400">
                  <span className="inline-flex items-center gap-1.5 font-semibold text-emerald-700 bg-emerald-50 border border-emerald-100 px-2 py-0.5 rounded-md">
                    <Sparkles size={11} />
                    Creada por el agente
                  </span>
                  {m.creada_en && <span>· {horaDe(m.creada_en)} h</span>}
                  <span className="ml-auto">ID {m.id}</span>
                </footer>
              </article>
            );
          })}
        </div>
      )}
    </div>
  );
};

export default MetricasModule;
