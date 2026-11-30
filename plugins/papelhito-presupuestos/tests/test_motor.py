"""Tests del motor. Correr desde la raíz del repo:  python -m unittest discover tests"""
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "skills" / "presupuestos" / "scripts"))
import papelhito as ph  # noqa: E402

INI = RAIZ / "skills" / "presupuestos" / "datos_iniciales"


def datos_temporales():
    tmp = Path(tempfile.mkdtemp())
    for fn in ph.COLECCIONES.values():
        shutil.copy(INI / fn, tmp / fn)
    return tmp


def pedido(nombre):
    return json.loads((RAIZ / "tests" / nombre).read_text(encoding="utf-8"))


class AgendaEjercicio(unittest.TestCase):
    """Reproduce el ejercicio de 50 agendas (papelhito_skill_presupuestos_estado.md, punto 5)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = datos_temporales()
        cls.res = ph.Calculo(ph.Datos(cls.tmp)).pedido(pedido("pedido_agenda_ejercicio.json"))
        cls.it = cls.res["items"][0]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_materiales_por_agenda(self):
        self.assertAlmostEqual(self.it["por_unidad"]["materiales"], 3604.62, delta=0.01)

    def test_mano_de_obra(self):
        self.assertAlmostEqual(self.it["rubros"]["mano_obra"], 120000, delta=0.01)

    def test_gastos_fijos(self):
        self.assertAlmostEqual(self.res["fijos_por_hora"], 782500 / 112, delta=0.001)
        self.assertAlmostEqual(self.it["rubros"]["gastos_fijos"], 174665.18, delta=0.01)

    def test_costo_total(self):
        self.assertAlmostEqual(self.it["costo_unitario_produccion"], 9497.92, delta=0.01)
        self.assertAlmostEqual(self.res["costo_total"], 474896.0, delta=0.5)

    def test_precio_margen_25(self):
        self.assertAlmostEqual(self.it["precio_unitario_sin_redondeo"], 9497.92 / 0.75, delta=0.02)
        self.assertEqual(self.it["lineas"][0]["precio_unitario"], 12670)  # redondeo hacia arriba a $10

    def test_ganancia_cierra(self):
        r = self.res["rubros"]
        self.assertAlmostEqual(sum(r.values()), self.res["total"], delta=0.01)


class Servicios(unittest.TestCase):
    def setUp(self):
        self.tmp = datos_temporales()
        d = ph.Datos(self.tmp)
        d.c["parametros"]["cargo_salida"]["valor"] = 8000
        self.d = d

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_vidriera_con_diseno_aparte_y_colocacion(self):
        ped = {"items": [{
            "descripcion": "Vinilo de corte para vidriera", "cantidad": 1,
            "materiales": [{"insumo": "vinilo_autoadhesivo_60", "cantidad": 2.5}, {"insumo": "transfer_30", "cantidad": 5}],
            "procesos": [{"nombre": "Corte", "min_persona": 10, "min_maquina": 20, "maquina": "plotter_sigmaster"},
                         {"nombre": "Depilado y transfer", "min_persona": 60}],
            "diseno": {"horas": 2, "nivel": "nuevo", "modo": "aparte", "descripcion": "Diseño del rotulado"},
            "en_sitio": {"horas": 2, "salidas": 1, "descripcion": "Colocación en vidriera"}}]}
        res = ph.Calculo(self.d).pedido(ped)
        it = res["items"][0]
        self.assertEqual([l["descripcion"] for l in it["lineas"]],
                         ["Vinilo de corte para vidriera", "Diseño del rotulado", "Colocación en vidriera", "Traslado (1 salida)"])
        tasa = res["fijos_por_hora"]
        self.assertAlmostEqual(it["rubros"]["diseno"], 2 * 10700 * 1.25, delta=0.01)
        self.assertAlmostEqual(it["rubros"]["traslado"], 8000)
        self.assertEqual(it["lineas"][3]["total"], 8000)  # traslado sin margen
        # fijos: (10+20+60 min taller) + 2 h diseño + 2 h en sitio
        self.assertAlmostEqual(it["rubros"]["gastos_fijos"], (1.5 + 2 + 2) * tasa, delta=0.01)
        self.assertAlmostEqual(it["rubros"]["mano_obra"], 70 / 60 * 4800 + 2 * 4800 * 1.3, delta=0.01)
        self.assertTrue(any("plotter" in a["texto"].lower() for a in res["avisos"]))  # desgaste sin datos

    def test_desgaste_maquina(self):
        self.d.c["maquinas"]["plotter_sigmaster"].update({"recambio": 1200000, "vida_meses": 60, "horas_mes": 20, "mant_mes": 5000})
        ped = {"items": [{"descripcion": "x", "cantidad": 3,
                          "procesos": [{"nombre": "corte", "min_maquina": 30, "maquina": "plotter_sigmaster"}]}]}
        it = ph.Calculo(self.d).pedido(ped)["items"][0]
        self.assertAlmostEqual(it["rubros"]["desgaste"], 3 * 0.5 * (1200000 / 60 + 5000) / 20, delta=0.01)

    def test_tramo_mayorista(self):
        ped = {"items": [{"descripcion": "x", "cantidad": 50, "materiales": [{"descripcion": "algo", "costo_unitario": 100}],
                          "aplicar_tramo": True}]}
        it = ph.Calculo(self.d).pedido(ped)["items"][0]
        self.assertAlmostEqual(it["margen_pct"], 25 - (25 - 12) * 3 / 4, delta=1e-9)
        self.assertEqual(it["tramo_desde"], 50)

    def test_diseno_amortizado(self):
        ped = {"items": [{"descripcion": "x", "cantidad": 25, "diseno": {"horas": 10, "nivel": "adaptacion", "modo": "amortizado",
                                                                       "unidades_amortizacion": 100}}]}
        res = ph.Calculo(self.d).pedido(ped)
        it = res["items"][0]
        total_dis = 10 * 10700 + 10 * res["fijos_por_hora"]
        self.assertAlmostEqual(it["rubros"]["diseno"], 10 * 10700 * 0.25, delta=0.01)
        self.assertAlmostEqual(it["diseno_pendiente_amortizar"], total_dis * 0.75, delta=0.01)


class Comandos(unittest.TestCase):
    def test_init_emitir_estado(self):
        tmp = Path(tempfile.mkdtemp())
        os.environ["PAPELHITO_CONFIG"] = str(tmp / "cfg.json")
        try:
            ph.CONFIG = Path(os.environ["PAPELHITO_CONFIG"])
            self.assertEqual(ph.main(["init", "--carpeta", str(tmp / "datos")]), 0)
            self.assertEqual(ph.main(["guardar", "insumos", "papel_a5_80", "precio=13000"]), 0)
            self.assertEqual(ph.Datos(tmp / "datos").c["insumos"]["papel_a5_80"]["precio"], 13000)
            self.assertEqual(ph.main(["emitir", str(RAIZ / "tests" / "pedido_agenda_ejercicio.json")]), 0)
            filas = ph.leer_registro(tmp / "datos")
            self.assertEqual(filas[0]["numero"][-3:], "001")
            self.assertEqual(ph.main(["estado", filas[0]["numero"], "aceptado"]), 0)
            self.assertEqual(ph.leer_registro(tmp / "datos")[0]["estado"], "aceptado")
        finally:
            shutil.rmtree(tmp)


class Mercado(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["PAPELHITO_CONFIG"] = str(self.tmp / "cfg.json")
        ph.CONFIG = Path(os.environ["PAPELHITO_CONFIG"])
        ph.main(["init", "--carpeta", str(self.tmp / "datos")])

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def inv(self, **cambios):
        e = {"id": "vinilo_esmerilado", "concepto": "Vinilo esmerilado, por metro", "tipo": "insumo", "unidad": "m",
             "rango": {"min": 9000, "max": 14000}, "sugerido": 11000, "criterio": "mediana de 3 precios",
             "justificacion": "Se descartó una liquidación.",
             "fuentes": [{"titulo": "Tienda A", "url": "https://a.example", "fecha": "2026-11-20", "dato": "$11.000 el metro"},
                         {"titulo": "Tienda B", "url": "https://b.example", "fecha": "2026-11-18", "dato": "$9.000 el metro"},
                         {"titulo": "Tienda C", "url": "https://c.example", "fecha": "2026-11-25", "dato": "$14.000 el metro"}],
             "aplicar": {"coleccion": "insumos", "id": "vinilo_esmerilado", "campos": {"nombre": "Vinilo esmerilado", "precio": 10500, "cantidad": 1, "unidad": "m"}}}
        e.update(cambios)
        f = self.tmp / "inv.json"
        f.write_text(json.dumps(e), encoding="utf-8")
        return str(f)

    def test_sin_fuentes_se_rechaza(self):
        self.assertEqual(ph.main(["mercado-guardar", self.inv(fuentes=[])]), 1)
        self.assertEqual(ph.Datos(self.tmp / "datos").c["mercado"], {})

    def test_fuente_sin_fecha_se_rechaza(self):
        self.assertEqual(ph.main(["mercado-guardar", self.inv(fuentes=[{"url": "https://a.example"}])]), 1)

    def test_aplica_el_valor_elegido_y_marca_estado(self):
        self.assertEqual(ph.main(["mercado-guardar", self.inv()]), 0)
        d = ph.Datos(self.tmp / "datos")
        reg = d.c["insumos"]["vinilo_esmerilado"]
        self.assertEqual(reg["precio"], 10500)  # lo que eligió Rocio, no el sugerido
        self.assertEqual(reg["estado"], "mercado")
        self.assertEqual(reg["ref_mercado"], "vinilo_esmerilado")
        self.assertIn("vinilo_esmerilado", d.c["mercado"])

    def test_el_aviso_muestra_la_fecha_de_mercado(self):
        ph.main(["mercado-guardar", self.inv()])
        d = ph.Datos(self.tmp / "datos")
        res = ph.Calculo(d).pedido({"items": [{"descripcion": "x", "cantidad": 2,
                                               "materiales": [{"insumo": "vinilo_esmerilado", "cantidad": 3}]}]})
        av = [a for a in res["avisos"] if a["nivel"] == "mercado"]
        self.assertEqual(len(av), 1)
        self.assertIn("referencia de mercado del " + ph.dt.date.today().strftime("%d/%m/%Y"), av[0]["texto"])
        self.assertAlmostEqual(res["items"][0]["por_unidad"]["materiales"], 3 * 10500)

    def test_guardar_con_archivo_y_pendientes(self):
        parche = self.tmp / "parche.json"
        parche.write_text(json.dumps({"precio": 15000, "cantidad": 1, "estado": "confirmado"}), encoding="utf-8")
        self.assertEqual(ph.main(["guardar", "insumos", "vinilo_autoadhesivo_60", "--archivo", str(parche)]), 0)
        r = ph.Datos(self.tmp / "datos").c["insumos"]["vinilo_autoadhesivo_60"]
        self.assertEqual((r["precio"], r["estado"]), (15000, "confirmado"))
        self.assertEqual(ph.main(["pendientes"]), 0)
        self.assertEqual(ph.main(["mercado-ver"]), 0)


if __name__ == "__main__":
    unittest.main()
