/** Fecha AAAA-MM-DD. */
export type Fecha = string;
/** Mes AAAA-MM. */
export type Mes = string;

export interface Entrada {
  /** La contribución omitida, en pesos (número o texto, hasta dos decimales). */
  monto: number | string;
  /** El último día en que debió pagarse (ya prorrogado si cayó en inhábil). */
  fechaLimite: Fecha;
  /** El día en que se paga. */
  fechaDePago: Fecha;
  /** INPC que no estén en los datos o que quiera sustituir, por mes: { '2026-11': '147.500' }. */
  inpc?: Record<Mes, string | number>;
  /** Tasas de prórroga de la Ley de Ingresos que no estén en los datos, por año: { '2020': '0.98' }. */
  tasasDeProrroga?: Record<string, string | number>;
  /** Por omisión true: recargos hasta por cinco años (CFF 21, segundo párrafo). */
  topeDeCincoAnios?: boolean;
  /** Por omisión 'truncar' en el cuarto decimal. */
  redondeo?: 'truncar' | 'redondear';
}

export interface LineaInpc {
  mes: Mes;
  valor: string;
  fuente: string;
  url: string | null;
  /** El mes que se pidió; difiere de `mes` cuando se usó el último publicado (CFF 17-A, segundo párrafo). */
  solicitado: Mes;
}

export interface MesDeMora {
  numero: number;
  desde: Fecha;
  hasta: Fecha;
  anio: number;
  /** Tasa mensual de mora aplicada a ese mes, en por ciento. */
  tasa: string;
}

export interface Resultado {
  contribucion: number;
  actualizacion: number;
  recargos: number;
  /** Contribución actualizada más recargos, con centavos. */
  total: number;
  /** Cada concepto ajustado a pesos (CFF 20) y su suma. */
  aPagar: { contribucion: number; actualizacion: number; recargos: number; total: number };
  /** Factor de actualización con cuatro decimales, como texto. */
  factor: string;
  inpcAntiguo: LineaInpc | null;
  inpcReciente: LineaInpc | null;
  /** Suma de las tasas mensuales de mora, en por ciento. */
  tasaTotal: string;
  mesesConRecargos: number;
  porAnio: { anio: number; meses: number; tasaMensual: string; fuente: string }[];
  detalle: MesDeMora[];
  avisos: string[];
  fundamento: string;
}

export declare const DATOS: {
  inpc: { titulo: string; base: string; fuente: string; fecha_de_consulta: Fecha; ultimo_mes: Mes; registros: { mes: Mes; valor: string; dof: Fecha; url: string; nota?: string }[] } & Record<string, unknown>;
  tasas: { titulo: string; fecha_de_consulta: Fecha; registros: { anio: number; tasa_de_prorroga: string; disposicion: string; dof: Fecha; url: string }[] } & Record<string, unknown>;
};

/** Ajuste del artículo 20 del CFF: de 1 a 50 centavos, a la unidad anterior; de 51 a 99, a la siguiente. */
export declare function ajustarAPesos(monto: number | string): number;
/** El INPC de un mes, o null si no está en los datos. */
export declare function inpc(mes: Mes, extra?: Record<Mes, string | number>): Omit<LineaInpc, 'solicitado'> | null;
/** Tasa de recargos por mora del año (prórroga + 50 %, a centésimos), o null si no hay dato. */
export declare function tasaDeRecargos(anio: number, tasasDeProrroga?: Record<string, string | number>): {
  anio: number; tasaDeProrroga: string; tasaDeMora: string; fuente: string; url: string | null;
} | null;
/** Factor del artículo 17-A del CFF: hasta el diezmilésimo y nunca menor a 1. */
export declare function factorDeActualizacion(inpcReciente: string | number, inpcAntiguo: string | number, opciones?: { redondeo?: 'truncar' | 'redondear' }): {
  factor: string; cociente: number; menorQueUno: boolean;
};
/** Sólo la actualización. */
export declare function actualizar(entrada: Entrada): {
  monto: number; mesMasAntiguo: Mes; mesMasReciente: Mes; inpcAntiguo: LineaInpc | null; inpcReciente: LineaInpc | null;
  factor: string; menorQueUno: boolean; montoActualizado: number; actualizacion: number; avisos: string[];
};
/** Sólo los recargos, sobre un monto ya actualizado. */
export declare function recargos(entrada: { montoActualizado: number | string; fechaLimite: Fecha; fechaDePago: Fecha; tasasDeProrroga?: Record<string, string | number>; topeDeCincoAnios?: boolean }): {
  montoActualizado: number; mesesTranscurridos: number; mesesConRecargos: number; tasaTotal: string; recargos: number;
  porAnio: { anio: number; meses: number; tasaMensual: string; fuente: string }[]; detalle: MesDeMora[]; avisos: string[];
};
/** Actualización, recargos e importe a pagar. */
export declare function calcular(entrada: Entrada): Resultado;
/** Qué datos trae esta versión. */
export declare function coberturaDeDatos(): {
  inpc: { desde: Mes; hasta: Mes; fechaDeConsulta: Fecha };
  tasas: { desde: number; hasta: number; fechaDeConsulta: Fecha };
};
