#!/usr/bin/env node
// recargos-y-actualizacion — línea de comandos.
import * as lib from '../src/index.js';

const AYUDA = `recargos-y-actualizacion — actualización (CFF 17-A) y recargos (CFF 21) de una contribución pagada tarde.

Uso:
  recargos-y-actualizacion calcular <monto> <fecha límite> <fecha de pago>   todo, paso a paso
  recargos-y-actualizacion factor <INPC reciente> <INPC antiguo>             sólo el factor
  recargos-y-actualizacion inpc <AAAA-MM>                                     el INPC de un mes y su DOF
  recargos-y-actualizacion tasa <año>                                         la tasa de recargos del año

Opciones:
  --inpc AAAA-MM=valor   agrega un INPC que no esté en los datos (puede repetirse)
  --sin-tope             recargos por más de cinco años (sólo casos del artículo 67 del CFF)
  --redondear            redondea el factor en vez de truncarlo en el cuarto decimal
  --json                 salida en JSON
  --ayuda                esta ayuda

Fechas como AAAA-MM-DD. Ejemplo: recargos-y-actualizacion calcular 10000 2026-02-17 2026-11-20`;

const pesos = (n) => n.toLocaleString('es-MX', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const enteros = (n) => n.toLocaleString('es-MX');

function principal(argv) {
  const args = argv.slice(2);
  if (args.length === 0 || args.some((a) => ['--ayuda', '-h', '--help'].includes(a))) {
    console.log(AYUDA);
    return args.length === 0 ? 2 : 0;
  }
  const json = args.includes('--json');
  const inpc = {};
  const pos = [];
  for (let i = 0; i < args.length; i++) {
    if (args[i] === '--inpc') {
      const [mes, valor] = String(args[++i] || '').split('=');
      if (!mes || !valor) throw new Error('Use --inpc AAAA-MM=valor, por ejemplo --inpc 2026-11=147.500');
      inpc[mes] = valor;
    } else if (!args[i].startsWith('--')) pos.push(args[i]);
  }
  const [comando, a, b, c] = pos;
  let r;
  let texto = [];
  switch ((comando || '').toLowerCase()) {
    case 'calcular': {
      r = lib.calcular({ monto: a, fechaLimite: b, fechaDePago: c, inpc, topeDeCincoAnios: !args.includes('--sin-tope'), redondeo: args.includes('--redondear') ? 'redondear' : 'truncar' });
      if (r.inpcAntiguo) {
        texto.push(`Factor de actualización: INPC de ${r.inpcReciente.mes} (${r.inpcReciente.valor}) / INPC de ${r.inpcAntiguo.mes} (${r.inpcAntiguo.valor}) = ${r.factor}`);
      } else texto.push(`Factor de actualización: ${r.factor}`);
      texto.push(`Contribución:   ${pesos(r.contribucion)}`);
      texto.push(`Actualización:  ${pesos(r.actualizacion)}`);
      texto.push(`Recargos:       ${pesos(r.recargos)}  (${r.mesesConRecargos} meses o fracción; tasa acumulada ${r.tasaTotal} %)`);
      for (const x of r.porAnio) texto.push(`                ${x.meses} mes(es) de ${x.anio} a ${x.tasaMensual} % — ${x.fuente}`);
      texto.push(`Total:          ${pesos(r.total)}`);
      texto.push(`A pagar (CFF 20): contribución ${enteros(r.aPagar.contribucion)} + actualización ${enteros(r.aPagar.actualizacion)} + recargos ${enteros(r.aPagar.recargos)} = ${enteros(r.aPagar.total)}`);
      break;
    }
    case 'factor':
      r = lib.factorDeActualizacion(a, b, { redondeo: args.includes('--redondear') ? 'redondear' : 'truncar' });
      texto = [`Factor: ${r.factor}${r.menorQueUno ? ' (el cociente fue menor a 1; CFF 17-A, quinto párrafo)' : ''}`];
      r.avisos = [];
      break;
    case 'inpc':
      r = lib.inpc(a, inpc);
      if (!r) { console.error(`No hay INPC de ${a} en los datos.`); return 1; }
      texto = [`INPC de ${r.mes}: ${r.valor} (${r.fuente}${r.url ? ', ' + r.url : ''})`];
      r = { ...r, avisos: [] };
      break;
    case 'tasa': {
      r = lib.tasaDeRecargos(Number(a));
      if (!r) { console.error(`No hay tasa de recargos para ${a} en los datos.`); return 1; }
      texto = [`${r.anio}: prórroga ${r.tasaDeProrroga} % mensual; mora ${r.tasaDeMora} % mensual (CFF 21: +50 %). ${r.fuente}`];
      r = { ...r, avisos: [] };
      break;
    }
    default:
      console.error(`Comando desconocido: «${comando}». Use «recargos-y-actualizacion --ayuda».`);
      return 2;
  }
  if (json) console.log(JSON.stringify(r, null, 2));
  else {
    console.log(texto.join('\n'));
    for (const av of r.avisos) console.log(`Aviso: ${av}`);
  }
  return 0;
}

try {
  process.exitCode = principal(process.argv);
} catch (e) {
  console.error(e.message);
  process.exitCode = 2;
}
