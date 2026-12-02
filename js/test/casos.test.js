import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import * as lib from '../src/index.js';

const aqui = dirname(fileURLToPath(import.meta.url));
const casos = JSON.parse(readFileSync(join(aqui, '..', '..', 'casos.json'), 'utf8'));

const entradaJs = (e) => ({ monto: e.monto, fechaLimite: e.fecha_limite, fechaDePago: e.fecha_de_pago, inpc: e.inpc });

for (const c of casos.calcular) {
  test(`Calcular: ${c.nombre}`, () => {
    const r = lib.calcular(entradaJs(c.entrada));
    assert.equal(r.factor, c.factor, 'factor');
    if ('inpc_antiguo' in c) assert.equal(r.inpcAntiguo.mes, c.inpc_antiguo, 'INPC antiguo');
    if ('inpc_reciente' in c) assert.equal(r.inpcReciente.mes, c.inpc_reciente, 'INPC reciente');
    if ('actualizacion' in c) assert.equal(r.actualizacion, c.actualizacion, 'actualización');
    if ('recargos' in c) assert.equal(r.recargos, c.recargos, 'recargos');
    assert.equal(r.tasaTotal, c.tasa_total, 'tasa total');
    assert.equal(r.mesesConRecargos, c.meses_con_recargos, 'meses');
    if ('por_anio' in c) assert.deepEqual(r.porAnio.map((x) => [x.anio, x.meses, x.tasaMensual]), c.por_anio);
    if ('a_pagar' in c) assert.deepEqual(r.aPagar, c.a_pagar);
    if ('detalle' in c) assert.deepEqual(r.detalle.map((d) => [d.desde, d.hasta]), c.detalle);
    if ('aviso_contiene' in c) assert.ok(r.avisos.some((a) => a.includes(c.aviso_contiene)), `aviso con «${c.aviso_contiene}»`);
  });
}

for (const c of casos.tasas_de_mora) {
  test(`Tasa de mora ${c.anio}`, () => {
    const r = lib.tasaDeRecargos(c.anio, c.prorroga_hipotetica ? { [c.anio]: c.prorroga_hipotetica } : undefined);
    assert.equal(r ? r.tasaDeMora : null, c.tasa);
  });
}

for (const c of casos.factor) {
  test(`Factor ${c.reciente}/${c.antiguo} ${c.redondeo || 'truncar'}`, () => {
    const r = lib.factorDeActualizacion(c.reciente, c.antiguo, { redondeo: c.redondeo });
    assert.equal(r.factor, c.factor);
    if ('menor_que_uno' in c) assert.equal(r.menorQueUno, c.menor_que_uno);
  });
}

for (const c of casos.ajuste_a_pesos) {
  test(`Ajuste a pesos de ${c.monto}`, () => assert.equal(lib.ajustarAPesos(c.monto), c.pesos));
}

for (const c of casos.errores) {
  test(`Error: ${c.nombre}`, () => {
    assert.throws(() => lib.calcular(entradaJs(c.entrada)), (e) => e.message.includes(c.contiene));
  });
}

test('Los datos de JavaScript son los de datos/', () => {
  const leer = (n) => JSON.parse(readFileSync(join(aqui, '..', '..', 'datos', n), 'utf8'));
  assert.deepEqual(lib.DATOS, { inpc: leer('inpc.json'), tasas: leer('tasas-de-recargos.json') });
});

test('Cada INPC y cada tasa trae su fuente oficial', () => {
  for (const r of lib.DATOS.inpc.registros) assert.match(r.url, /^https:\/\/(www\.)?dof\.gob\.mx\//);
  for (const r of lib.DATOS.tasas.registros) assert.match(r.url, /^https:\/\/(www\.)?dof\.gob\.mx\//);
});

test('Línea de comandos', () => {
  const cli = join(aqui, '..', 'bin', 'cli.js');
  const s = execFileSync(process.execPath, [cli, 'calcular', '10000', '2026-02-17', '2026-11-20', '--json'], { encoding: 'utf8' });
  assert.equal(JSON.parse(s).aPagar.total, 12358);
  const t = execFileSync(process.execPath, [cli, 'calcular', '10000', '2026-02-17', '2026-11-20'], { encoding: 'utf8' });
  assert.match(t, /12,358/);
  assert.throws(() => execFileSync(process.execPath, [cli, 'calcular', '10000', '2026-02-30', '2026-11-20'], { stdio: 'pipe' }), (e) => e.status === 2);
});
