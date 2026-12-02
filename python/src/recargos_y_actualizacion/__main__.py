"""Línea de comandos de recargos-y-actualizacion."""

from __future__ import annotations

import json
import sys
from typing import List

from . import calcular, factor_de_actualizacion, inpc, tasa_de_recargos

AYUDA = """recargos-y-actualizacion — actualización (CFF 17-A) y recargos (CFF 21) de una contribución pagada tarde.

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

Fechas como AAAA-MM-DD. Ejemplo: recargos-y-actualizacion calcular 10000 2026-02-17 2026-11-20"""


def _pesos(n: float) -> str:
    return f"{n:,.2f}"


def principal(argv: List[str]) -> int:
    args = argv[1:]
    if not args or any(a in ("--ayuda", "-h", "--help") for a in args):
        print(AYUDA)
        return 2 if not args else 0
    como_json = "--json" in args
    redondeo = "redondear" if "--redondear" in args else "truncar"
    extra = {}
    pos: List[str] = []
    i = 0
    while i < len(args):
        if args[i] == "--inpc":
            i += 1
            mes, _, valor = (args[i] if i < len(args) else "").partition("=")
            if not mes or not valor:
                raise ValueError("Use --inpc AAAA-MM=valor, por ejemplo --inpc 2026-11=147.500")
            extra[mes] = valor
        elif not args[i].startswith("--"):
            pos.append(args[i])
        i += 1
    pos += [None] * 4
    comando, a, b, c = (pos[0] or "").lower(), pos[1], pos[2], pos[3]
    if comando == "calcular":
        r = calcular(a, b, c, extra or None, None, "--sin-tope" not in args, redondeo)
        texto = []
        if r["inpc_antiguo"]:
            texto.append(f"Factor de actualización: INPC de {r['inpc_reciente']['mes']} ({r['inpc_reciente']['valor']}) / "
                         f"INPC de {r['inpc_antiguo']['mes']} ({r['inpc_antiguo']['valor']}) = {r['factor']}")
        else:
            texto.append(f"Factor de actualización: {r['factor']}")
        texto.append(f"Contribución:   {_pesos(r['contribucion'])}")
        texto.append(f"Actualización:  {_pesos(r['actualizacion'])}")
        texto.append(f"Recargos:       {_pesos(r['recargos'])}  ({r['meses_con_recargos']} meses o fracción; "
                     f"tasa acumulada {r['tasa_total']} %)")
        for x in r["por_anio"]:
            texto.append(f"                {x['meses']} mes(es) de {x['anio']} a {x['tasa_mensual']} % — {x['fuente']}")
        texto.append(f"Total:          {_pesos(r['total'])}")
        p = r["a_pagar"]
        texto.append(f"A pagar (CFF 20): contribución {p['contribucion']:,} + actualización {p['actualizacion']:,} + "
                     f"recargos {p['recargos']:,} = {p['total']:,}")
    elif comando == "factor":
        r = factor_de_actualizacion(a, b, redondeo)
        texto = [f"Factor: {r['factor']}" + (" (el cociente fue menor a 1; CFF 17-A, quinto párrafo)" if r["menor_que_uno"] else "")]
        r["avisos"] = []
    elif comando == "inpc":
        r = inpc(a, extra or None)
        if not r:
            print(f"No hay INPC de {a} en los datos.", file=sys.stderr)
            return 1
        texto = [f"INPC de {r['mes']}: {r['valor']} ({r['fuente']}{', ' + r['url'] if r['url'] else ''})"]
        r = dict(r, avisos=[])
    elif comando == "tasa":
        r = tasa_de_recargos(int(a)) if a and a.isdigit() else None
        if not r:
            print(f"No hay tasa de recargos para {a} en los datos.", file=sys.stderr)
            return 1
        texto = [f"{r['anio']}: prórroga {r['tasa_de_prorroga']} % mensual; mora {r['tasa_de_mora']} % mensual "
                 f"(CFF 21: +50 %). {r['fuente']}"]
        r = dict(r, avisos=[])
    else:
        print(f"Comando desconocido: «{pos[0]}». Use «recargos-y-actualizacion --ayuda».", file=sys.stderr)
        return 2
    if como_json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print("\n".join(texto))
        for av in r["avisos"]:
            print(f"Aviso: {av}")
    return 0


def main() -> None:
    try:
        sys.exit(principal(sys.argv))
    except ValueError as e:
        print(str(e), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
