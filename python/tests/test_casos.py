import json
import pathlib
import subprocess
import sys
import unittest

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "src"))

import recargos_y_actualizacion as lib  # noqa: E402

CASOS = json.loads((AQUI.parent.parent / "casos.json").read_text(encoding="utf-8"))


def entrada(e):
    return dict(monto=e["monto"], fecha_limite=e["fecha_limite"], fecha_de_pago=e["fecha_de_pago"], inpc=e.get("inpc"))


class Pruebas(unittest.TestCase):
    def test_calcular(self):
        for c in CASOS["calcular"]:
            with self.subTest(c["nombre"]):
                r = lib.calcular(**entrada(c["entrada"]))
                self.assertEqual(r["factor"], c["factor"])
                if "inpc_antiguo" in c:
                    self.assertEqual(r["inpc_antiguo"]["mes"], c["inpc_antiguo"])
                if "inpc_reciente" in c:
                    self.assertEqual(r["inpc_reciente"]["mes"], c["inpc_reciente"])
                if "actualizacion" in c:
                    self.assertEqual(r["actualizacion"], c["actualizacion"])
                if "recargos" in c:
                    self.assertEqual(r["recargos"], c["recargos"])
                self.assertEqual(r["tasa_total"], c["tasa_total"])
                self.assertEqual(r["meses_con_recargos"], c["meses_con_recargos"])
                if "por_anio" in c:
                    self.assertEqual([[x["anio"], x["meses"], x["tasa_mensual"]] for x in r["por_anio"]], c["por_anio"])
                if "a_pagar" in c:
                    self.assertEqual(r["a_pagar"], c["a_pagar"])
                if "detalle" in c:
                    self.assertEqual([[d["desde"], d["hasta"]] for d in r["detalle"]], c["detalle"])
                if "aviso_contiene" in c:
                    self.assertTrue(any(c["aviso_contiene"] in a for a in r["avisos"]), c["aviso_contiene"])

    def test_tasas(self):
        for c in CASOS["tasas_de_mora"]:
            with self.subTest(c["anio"]):
                extra = {str(c["anio"]): c["prorroga_hipotetica"]} if "prorroga_hipotetica" in c else None
                r = lib.tasa_de_recargos(c["anio"], extra)
                self.assertEqual(r["tasa_de_mora"] if r else None, c["tasa"])

    def test_factor(self):
        for c in CASOS["factor"]:
            with self.subTest(c):
                r = lib.factor_de_actualizacion(c["reciente"], c["antiguo"], c.get("redondeo", "truncar"))
                self.assertEqual(r["factor"], c["factor"])
                if "menor_que_uno" in c:
                    self.assertEqual(r["menor_que_uno"], c["menor_que_uno"])

    def test_ajuste(self):
        for c in CASOS["ajuste_a_pesos"]:
            with self.subTest(c["monto"]):
                self.assertEqual(lib.ajustar_a_pesos(c["monto"]), c["pesos"])

    def test_errores(self):
        for c in CASOS["errores"]:
            with self.subTest(c["nombre"]):
                with self.assertRaises(ValueError) as e:
                    lib.calcular(**entrada(c["entrada"]))
                self.assertIn(c["contiene"], str(e.exception))

    def test_datos_iguales_a_la_fuente(self):
        raiz = AQUI.parent.parent / "datos"
        self.assertEqual(lib.DATOS["inpc"], json.loads((raiz / "inpc.json").read_text(encoding="utf-8")))
        self.assertEqual(lib.DATOS["tasas"], json.loads((raiz / "tasas-de-recargos.json").read_text(encoding="utf-8")))

    def test_linea_de_comandos(self):
        entorno = {"PYTHONPATH": str(AQUI.parent / "src"), "PYTHONIOENCODING": "utf-8"}
        base = [sys.executable, "-m", "recargos_y_actualizacion", "calcular", "10000", "2026-02-17", "2026-11-20"]
        r = subprocess.run(base + ["--json"], capture_output=True, text=True, env=entorno, encoding="utf-8")
        self.assertEqual(json.loads(r.stdout)["a_pagar"]["total"], 12358)
        t = subprocess.run(base, capture_output=True, text=True, env=entorno, encoding="utf-8")
        self.assertIn("12,358", t.stdout)
        m = subprocess.run(base[:4] + ["10000", "2026-02-30", "2026-11-20"], capture_output=True, text=True,
                           env=entorno, encoding="utf-8")
        self.assertEqual(m.returncode, 2)


if __name__ == "__main__":
    unittest.main()
