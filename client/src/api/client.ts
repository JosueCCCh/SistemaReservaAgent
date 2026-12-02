export interface Laboratorio {
  id: number;
  nombre: string;
  escuela: string;
  permite_reserva: number;
}

export interface Equipo {
  id: number;
  laboratorio_id: number;
  codigo: string;
  nombre: string;
  estado: 'operativo' | 'mantenimiento' | 'baja';
  laboratorio_nombre?: string;
}

export interface DisponibilidadResponse {
  laboratorio: string;
  laboratorio_id: number;
  fecha: string;
  dia: string;
  horario_atencion: string[];
  horas_libres: string[];
  nota?: string;
  error?: string;
}

export interface Reserva {
  id: number;
  laboratorio_id: number;
  fecha: string;
  hora_inicio: string;
  hora_fin: string;
  codigo_estudiante: string;
  nombre: string;
  correo: string;
  estado: 'activa' | 'cancelada';
  creada_en: string;
  laboratorio_nombre?: string;
}

export interface FragmentoCita {
  cita: string;
  laboratorio: string;
  escuela: string;
  tipo: string;
  texto: string;
}

export type GraficoTipo = 'barras' | 'linea' | 'dona' | 'kpi';

export interface Metrica {
  id: string;
  titulo: string;
  subtitulo: string;
  tipo: GraficoTipo;
  etiquetas: string[];
  valores: number[];
  descripcion: string;
  unidad: string;
  creada_en: string;
  creada_por: string;
}

export interface RespuestaChat {
  respuesta: string;
  metricas: Metrica[];
}

const API_BASE = import.meta.env.VITE_API_URL ? String(import.meta.env.VITE_API_URL).replace(/\/$/, '') : '';

export const api = {
  async getLaboratorios(): Promise<Laboratorio[]> {
    const res = await fetch(`${API_BASE}/api/laboratorios`);
    return res.json();
  },

  async getEquipos(params?: { laboratorioId?: number; estado?: string; q?: string }): Promise<Equipo[]> {
    const query = new URLSearchParams();
    if (params?.laboratorioId) query.set('laboratorioId', String(params.laboratorioId));
    if (params?.estado) query.set('estado', params.estado);
    if (params?.q) query.set('q', params.q);
    const res = await fetch(`${API_BASE}/api/equipos?${query}`);
    return res.json();
  },

  async getDisponibilidad(laboratorioId: number, fecha: string): Promise<DisponibilidadResponse> {
    const res = await fetch(`${API_BASE}/api/disponibilidad?laboratorioId=${laboratorioId}&fecha=${fecha}`);
    return res.json();
  },

  async getCalendario(laboratorioId: number, fecha: string) {
    const res = await fetch(`${API_BASE}/api/calendario?laboratorioId=${laboratorioId}&fecha=${fecha}`);
    return res.json();
  },

  async crearReserva(data: {
    laboratorioId: number;
    fecha: string;
    horaInicio: string;
    horaFin: string;
    codigoEstudiante: string;
    nombre: string;
    correo: string;
  }) {
    const res = await fetch(`${API_BASE}/api/reservas`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    return res.json();
  },

  async cancelarReserva(reservaId: number, codigoEstudiante: string) {
    const res = await fetch(`${API_BASE}/api/reservas/${reservaId}`, {
      method: 'DELETE',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ codigoEstudiante })
    });
    return res.json();
  },

  async getReservas(codigoEstudiante?: string): Promise<Reserva[]> {
    const query = new URLSearchParams();
    if (codigoEstudiante) query.set('codigoEstudiante', codigoEstudiante);
    const res = await fetch(`${API_BASE}/api/reservas?${query}`);
    return res.json();
  },

  async buscarReglamentos(q: string, laboratorio?: string): Promise<{ resultados: FragmentoCita[]; nota?: string; error?: string }> {
    const query = new URLSearchParams({ q });
    if (laboratorio) query.set('laboratorio', laboratorio);
    const res = await fetch(`${API_BASE}/api/reglamentos/buscar?${query}`);
    return res.json();
  },

  async getDocumentos() {
    const res = await fetch(`${API_BASE}/api/reglamentos/documentos`);
    return res.json();
  },

  async getMetricas(sessionId: string): Promise<Metrica[]> {
    const res = await fetch(`${API_BASE}/api/metricas?sessionId=${encodeURIComponent(sessionId)}`);
    if (!res.ok) return [];
    const data = await res.json();
    return Array.isArray(data.metricas) ? data.metricas : [];
  },

  async eliminarMetrica(sessionId: string, metricaId: string): Promise<boolean> {
    const res = await fetch(
      `${API_BASE}/api/metricas/${metricaId}?sessionId=${encodeURIComponent(sessionId)}`,
      { method: 'DELETE' }
    );
    return res.ok;
  },

  async enviarChat(
    mensaje: string,
    historial: { role: string; content: string }[],
    sessionId = ''
  ): Promise<RespuestaChat> {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 45000);
    try {
      const res = await fetch(`${API_BASE}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mensaje, historial, sessionId }),
        signal: controller.signal
      });
      if (!res.ok) {
        throw new Error(`HTTP ${res.status}`);
      }
      const data = await res.json();
      return {
        respuesta: data.respuesta,
        metricas: Array.isArray(data.metricas) ? data.metricas : []
      };
    } finally {
      clearTimeout(timeoutId);
    }
  }
};
