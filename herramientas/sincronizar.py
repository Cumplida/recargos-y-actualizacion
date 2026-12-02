"""Copia los archivos que viven en más de un lugar (licencia, datos, biblioteca para la página).

Los datos oficiales viven en datos/*.json; de ahí salen js/src/datos.js (módulo de JavaScript) y la copia del paquete
de Python. Nunca se editan a mano las copias.

    python3 herramientas/sincronizar.py            copia
    python3 herramientas/sincronizar.py --revisar  sólo revisa; sale con 1 si algo difiere (lo usa el CI)
"""

import json
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
NOMBRE = "recargos-y-actualizacion"
MODULO = "recargos_y_actualizacion"
# Clave del objeto en JavaScript -> archivo en datos/.
DATOS = {"inpc": "inpc.json", "tasas": "tasas-de-recargos.json"}


def modulo_js() -> bytes:
    todo = {clave: json.loads((RAIZ / "datos" / n).read_text(encoding="utf-8")) for clave, n in DATOS.items()}
    return ("// Generado por herramientas/sincronizar.py desde datos/. No se edita a mano.\n"
            "export default " + json.dumps(todo, ensure_ascii=False, indent=2) + ";\n").encode("utf-8")


def destinos():
    """(destino, contenido) de cada copia."""
    lic = (RAIZ / "LICENSE").read_bytes()
    yield "js/LICENSE", lic
    yield "python/LICENSE", lic
    js = modulo_js()
    yield "js/src/datos.js", js
    for n in DATOS.values():
        yield f"python/src/{MODULO}/datos/{n}", (RAIZ / "datos" / n).read_bytes()
    yield f"docs/lib/{NOMBRE}.js", (RAIZ / "js" / "src" / "index.js").read_bytes()
    yield "docs/lib/datos.js", js


def main() -> int:
    revisar = "--revisar" in sys.argv
    distintos = []
    for destino, contenido in destinos():
        d = RAIZ / destino
        if d.exists() and d.read_bytes() == contenido:
            continue
        if revisar:
            distintos.append(destino)
        else:
            d.parent.mkdir(parents=True, exist_ok=True)
            d.write_bytes(contenido)
            print("actualizado", destino)
    if distintos:
        print("Difieren de su origen (corra herramientas/sincronizar.py):", ", ".join(distintos))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
