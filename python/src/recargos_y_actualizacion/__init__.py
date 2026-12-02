"""recargos-y-actualizacion: actualización (CFF 17-A) y recargos (CFF 21) de contribuciones, sin dependencias.

Licencia MIT. https://github.com/Cumplida/recargos-y-actualizacion
"""

from __future__ import annotations

import calendar as _calendar
import datetime as _dt
import json as _json
import pathlib as _pathlib
import re as _re
from typing import Any, Dict, List, Optional

__version__ = "0.1.0"

__all__ = [
    "DATOS",
    "ajustar_a_pesos",
    "inpc",
    "tasa_de_recargos",
    "factor_de_actualizacion",
    "actualizar",
    "recargos",
    "calcular",
    "cobertura_de_datos",
]

_DIR = _pathlib.Path(__file__).resolve().parent / "datos"
DATOS: Dict[str, Any] = {
    "inpc": _json.loads((_DIR / "inpc.json").read_text(encoding="utf-8")),
    "tasas": _json.loads((_DIR / "tasas-de-recargos.json").read_text(encoding="utf-8")),
}

_MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
          "noviembre", "diciembre"]


def _leer_fecha(fecha: Any, nombre: str) -> _dt.date:
    if not isinstance(fecha, str) or not _re.fullmatch(r"\d{4}-\d{2}-\d{2}", fecha):
        raise ValueError(f"La {nombre} debe ir como AAAA-MM-DD (por ejemplo 2026-02-17); se recibió «{fecha}».")
    try:
        return _dt.date.fromisoformat(fecha)
    except ValueError:
        raise ValueError(f"La {nombre} «{fecha}» no existe en el calendario.") from None


def _mes_texto(d: _dt.date) -> str:
    return f"{d.year}-{d.month:02d}"


def _nombre_mes(mes: str) -> str:
    return f"{_MESES[int(mes[5:7]) - 1]} de {mes[0:4]}"


def _mes_anterior(mes: str) -> str:
    a, m = int(mes[0:4]), int(mes[5:7]) - 1
    if m == 0:
        a, m = a - 1, 12
    return f"{a}-{m:02d}"


def _sumar_meses(d: _dt.date, n: int) -> _dt.date:
    total = d.year * 12 + (d.month - 1) + n
    a, m = total // 12, total % 12 + 1
    return _dt.date(a, m, min(d.day, _calendar.monthrange(a, m)[1]))


def _a_milesimos(valor: Any, que: str) -> int:
    s = f"{valor:.3f}" if isinstance(valor, float) else str(valor).strip()
    if not _re.fullmatch(r"\d+(\.\d{1,3})?", s):
        raise ValueError(f"{que} debe ser un número con hasta tres decimales; se recibió «{valor}».")
    ent, _, dec = s.partition(".")
    return int(ent) * 1000 + int((dec + "000")[:3])


def _a_centavos(monto: Any) -> int:
    s = f"{monto:.2f}" if isinstance(monto, float) else str(monto).strip().replace(",", "")
    if not _re.fullmatch(r"\d+(\.\d{1,2})?", s):
        raise ValueError(f"El monto debe ser un número positivo con hasta dos decimales; se recibió «{monto}».")
    ent, _, dec = s.partition(".")
    return int(ent) * 100 + int((dec + "00")[:2])


def _a_pesos(c: int) -> float:
    return c / 100


def _multiplicar_redondear(a: int, b: int, divisor: int) -> int:
    return (a * b * 2 + divisor) // (2 * divisor)


def ajustar_a_pesos(monto: Any) -> int:
    """Ajuste del artículo 20 del CFF: de 1 a 50 centavos, a la unidad anterior; de 51 a 99, a la siguiente."""
    c = _a_centavos(monto)
    pesos, cent = divmod(c, 100)
    return pesos + 1 if cent >= 51 else pesos


def _tabla_inpc(extra: Optional[Dict[str, Any]] = None) -> Dict[str, Dict[str, Any]]:
    t = {r["mes"]: {"mes": r["mes"], "valor": r["valor"], "fuente": f"DOF del {r['dof']}", "url": r["url"]}
         for r in DATOS["inpc"]["registros"]}
    for mes, valor in (extra or {}).items():
        if not _re.fullmatch(r"\d{4}-\d{2}", mes):
            raise ValueError(f"El mes del INPC debe ir como AAAA-MM; se recibió «{mes}».")
        t[mes] = {"mes": mes, "valor": str(valor), "fuente": "Proporcionado por quien hace el cálculo", "url": None}
    return t


def inpc(mes: str, extra: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
    """El INPC de un mes (AAAA-MM), o None si no está en los datos."""
    return _tabla_inpc(extra).get(mes)


def tasa_de_recargos(anio: int, tasas_de_prorroga: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
    """Tasa mensual de recargos por mora de un año: la de prórroga incrementada en 50 %, a centésimos (CFF 21)."""
    tasas_de_prorroga = tasas_de_prorroga or {}
    url = None
    if str(anio) in tasas_de_prorroga:
        prorroga = str(tasas_de_prorroga[str(anio)])
        fuente = "Proporcionada por quien hace el cálculo"
    else:
        r = next((x for x in DATOS["tasas"]["registros"] if x["anio"] == anio), None)
        if r is None:
            return None
        prorroga = r["tasa_de_prorroga"]
        fuente = f"{r['disposicion']} (DOF del {r['dof']})"
        url = r["url"]
    p = _a_milesimos(prorroga, "La tasa de prórroga")
    milesimas = p * 3 // 2
    centesimas = (milesimas + 5) // 10
    return {"anio": anio, "tasa_de_prorroga": prorroga, "tasa_de_mora": f"{centesimas // 100}.{centesimas % 100:02d}",
            "fuente": fuente, "url": url}


def factor_de_actualizacion(inpc_reciente: Any, inpc_antiguo: Any, redondeo: str = "truncar") -> Dict[str, Any]:
    """Factor del artículo 17-A del CFF, hasta el diezmilésimo; si es menor a 1, es 1."""
    r = _a_milesimos(inpc_reciente, "El INPC reciente")
    a = _a_milesimos(inpc_antiguo, "El INPC antiguo")
    if a == 0:
        raise ValueError("El INPC antiguo no puede ser cero.")
    if redondeo not in ("truncar", "redondear"):
        raise ValueError("El redondeo debe ser «truncar» o «redondear».")
    d = (r * 10000) // a if redondeo == "truncar" else (r * 20000 + a) // (2 * a)
    ajustado = d < 10000
    f = 10000 if ajustado else d
    return {"factor": f"{f // 10000}.{f % 10000:04d}", "cociente": r / a, "menor_que_uno": ajustado}


def _linea_inpc(t, mes: str, avisos: List[str], papel: str) -> Dict[str, Any]:
    if mes in t:
        return dict(t[mes], solicitado=mes)
    regs = DATOS["inpc"]["registros"]
    if papel == "antiguo":
        raise ValueError(
            f"No hay INPC de {_nombre_mes(mes)} en los datos (van de {_nombre_mes(regs[0]['mes'])} a "
            f"{_nombre_mes(DATOS['inpc']['ultimo_mes'])}). Proporciónelo en la opción «inpc» con su fuente; no se estima."
        )
    anteriores = sorted(m for m in t if m < mes)
    if not anteriores:
        raise ValueError(f"No hay ningún INPC anterior a {_nombre_mes(mes)} en los datos.")
    ultimo = anteriores[-1]
    avisos.append(
        f"El INPC de {_nombre_mes(mes)} no está en los datos de esta versión (el último es el de {_nombre_mes(ultimo)}, "
        f"consultado el {DATOS['inpc']['fecha_de_consulta']}). Si el INEGI todavía no lo publica, el artículo 17-A, "
        "segundo párrafo, manda usar el último publicado, que es el que se usó. Si ya se publicó, páselo en la opción "
        "«inpc» y el resultado cambiará."
    )
    return dict(t[ultimo], solicitado=mes)


def actualizar(monto: Any, fecha_limite: str, fecha_de_pago: str, inpc: Optional[Dict[str, Any]] = None,
               redondeo: str = "truncar") -> Dict[str, Any]:
    """Actualiza un monto desde el mes en que debió pagarse hasta el mes en que se paga (CFF 17-A y 21)."""
    centavos = _a_centavos(monto)
    lim = _leer_fecha(fecha_limite, "fecha límite de pago")
    pago = _leer_fecha(fecha_de_pago, "fecha de pago")
    avisos: List[str] = []
    mes_antiguo, mes_reciente = _mes_texto(lim), _mes_texto(pago)
    if pago <= lim or mes_reciente == mes_antiguo:
        if pago <= lim:
            avisos.append("El pago se hace a más tardar en la fecha límite: no hay actualización ni recargos.")
        else:
            avisos.append("El pago se hace en el mismo mes en que vencía: no hay actualización, porque no se actualiza "
                          "por fracciones de mes (CFF, artículo 17-A, primer párrafo).")
        return {"monto": _a_pesos(centavos), "mes_mas_antiguo": mes_antiguo, "mes_mas_reciente": mes_reciente,
                "inpc_antiguo": None, "inpc_reciente": None, "factor": "1.0000", "menor_que_uno": False,
                "monto_actualizado": _a_pesos(centavos), "actualizacion": 0.0, "avisos": avisos}
    t = _tabla_inpc(inpc)
    antiguo = _linea_inpc(t, _mes_anterior(mes_antiguo), avisos, "antiguo")
    reciente = _linea_inpc(t, _mes_anterior(mes_reciente), avisos, "reciente")
    f = factor_de_actualizacion(reciente["valor"], antiguo["valor"], redondeo)
    if f["menor_que_uno"]:
        avisos.append(f"El cociente de los INPC ({f['cociente']:.6f}) es menor a 1: el factor es 1 "
                      "(CFF, artículo 17-A, quinto párrafo).")
    actualizado = _multiplicar_redondear(centavos, int(f["factor"].replace(".", "")), 10000)
    return {"monto": _a_pesos(centavos), "mes_mas_antiguo": mes_antiguo, "mes_mas_reciente": mes_reciente,
            "inpc_antiguo": antiguo, "inpc_reciente": reciente, "factor": f["factor"],
            "menor_que_uno": f["menor_que_uno"], "monto_actualizado": _a_pesos(actualizado),
            "actualizacion": _a_pesos(actualizado - centavos), "avisos": avisos}


def _meses_de_mora(lim: _dt.date, pago: _dt.date) -> List[Dict[str, Any]]:
    meses = []
    for k in range(1, 12 * 200 + 1):
        inicio = _sumar_meses(lim, k - 1) + _dt.timedelta(days=1)
        if inicio > pago:
            break
        meses.append({"numero": k, "desde": inicio.isoformat(), "hasta": _sumar_meses(lim, k).isoformat()})
    return meses


def recargos(monto_actualizado: Any, fecha_limite: str, fecha_de_pago: str,
             tasas_de_prorroga: Optional[Dict[str, Any]] = None, tope_de_cinco_anios: bool = True) -> Dict[str, Any]:
    """Recargos del artículo 21 del CFF sobre un monto ya actualizado."""
    centavos = _a_centavos(monto_actualizado)
    lim = _leer_fecha(fecha_limite, "fecha límite de pago")
    pago = _leer_fecha(fecha_de_pago, "fecha de pago")
    avisos: List[str] = []
    meses = [] if pago <= lim else _meses_de_mora(lim, pago)
    transcurridos = len(meses)
    if tope_de_cinco_anios and len(meses) > 60:
        meses = meses[:60]
        avisos.append(f"Transcurrieron {transcurridos} meses o fracción; los recargos se causan hasta por cinco años "
                      "(CFF, artículo 21, segundo párrafo): se cuentan los primeros 60 meses desde el vencimiento.")
    if not tope_de_cinco_anios and transcurridos > 60:
        avisos.append("Se calcularon recargos por más de cinco años: sólo procede en los casos del artículo 67 del CFF "
                      "(segundo párrafo del artículo 21).")
    detalle = []
    faltan = set()
    for mes in meses:
        anio = int(mes["desde"][0:4])
        t = tasa_de_recargos(anio, tasas_de_prorroga)
        if t is None:
            faltan.add(anio)
        detalle.append(dict(mes, anio=anio, tasa=t["tasa_de_mora"] if t else None))
    if faltan:
        hay = [r["anio"] for r in DATOS["tasas"]["registros"]]
        raise ValueError(f"No hay tasa de recargos para {', '.join(str(a) for a in sorted(faltan))} en los datos "
                         f"(hay de {hay[0]} a {hay[-1]}). Pásela en «tasas_de_prorroga» con la de la Ley de Ingresos de "
                         "ese año; no se estima.")
    suma = sum(int(d["tasa"].replace(".", "")) for d in detalle)
    importe = _multiplicar_redondear(centavos, suma, 10000)
    por_anio: Dict[int, Dict[str, Any]] = {}
    for d in detalle:
        if d["anio"] not in por_anio:
            por_anio[d["anio"]] = {"anio": d["anio"], "meses": 0, "tasa_mensual": d["tasa"],
                                   "fuente": tasa_de_recargos(d["anio"], tasas_de_prorroga)["fuente"]}
        por_anio[d["anio"]]["meses"] += 1
    return {"monto_actualizado": _a_pesos(centavos), "meses_transcurridos": transcurridos,
            "meses_con_recargos": len(detalle), "tasa_total": f"{suma // 100}.{suma % 100:02d}",
            "recargos": _a_pesos(importe), "por_anio": list(por_anio.values()), "detalle": detalle, "avisos": avisos}


def calcular(monto: Any, fecha_limite: str, fecha_de_pago: str, inpc: Optional[Dict[str, Any]] = None,
             tasas_de_prorroga: Optional[Dict[str, Any]] = None, tope_de_cinco_anios: bool = True,
             redondeo: str = "truncar") -> Dict[str, Any]:
    """Actualización y recargos de una contribución pagada tarde, con el importe a pagar ajustado a pesos (CFF 20)."""
    act = actualizar(monto, fecha_limite, fecha_de_pago, inpc, redondeo)
    rec = recargos(act["monto_actualizado"], fecha_limite, fecha_de_pago, tasas_de_prorroga, tope_de_cinco_anios)
    contribucion = ajustar_a_pesos(act["monto"])
    actualizacion = ajustar_a_pesos(act["actualizacion"])
    recargo = ajustar_a_pesos(rec["recargos"])
    return {
        "contribucion": act["monto"],
        "actualizacion": act["actualizacion"],
        "recargos": rec["recargos"],
        "total": _a_pesos(_a_centavos(act["monto_actualizado"]) + _a_centavos(rec["recargos"])),
        "a_pagar": {"contribucion": contribucion, "actualizacion": actualizacion, "recargos": recargo,
                    "total": contribucion + actualizacion + recargo},
        "factor": act["factor"],
        "inpc_antiguo": act["inpc_antiguo"],
        "inpc_reciente": act["inpc_reciente"],
        "tasa_total": rec["tasa_total"],
        "meses_con_recargos": rec["meses_con_recargos"],
        "por_anio": rec["por_anio"],
        "detalle": rec["detalle"],
        "avisos": list(dict.fromkeys(act["avisos"] + rec["avisos"])),
        "fundamento": "CFF, artículos 17-A (actualización), 21 (recargos) y 20 (ajuste a pesos); tasas de la Ley de "
                      "Ingresos de cada año",
    }


def cobertura_de_datos() -> Dict[str, Any]:
    """Qué datos trae esta versión."""
    r = DATOS["inpc"]["registros"]
    t = DATOS["tasas"]["registros"]
    return {"inpc": {"desde": r[0]["mes"], "hasta": DATOS["inpc"]["ultimo_mes"],
                     "fecha_de_consulta": DATOS["inpc"]["fecha_de_consulta"]},
            "tasas": {"desde": t[0]["anio"], "hasta": t[-1]["anio"], "fecha_de_consulta": DATOS["tasas"]["fecha_de_consulta"]}}
