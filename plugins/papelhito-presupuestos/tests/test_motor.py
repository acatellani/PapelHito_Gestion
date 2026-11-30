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


class Tercerizados(unittest.TestCase):
    def setUp(self):
        self.tmp = datos_temporales()
        self.d = ph.Datos(self.tmp)
        self.d.c["tercerizados"]["corte_vinilo_x"] = {"nombre": "Corte de vinilo", "proveedor": "Taller X", "unidad": "m",
                                                      "precio": 7000, "minimo": 12000, "estado": "confirmado"}

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def calc(self, items):
        return ph.Calculo(self.d).pedido({"items": items})

    def test_linea_aparte_con_margen_50_y_coordinacion(self):
        res = self.calc([{"descripcion": "Rotulado", "cantidad": 1, "materiales": [{"descripcion": "Vinilo", "costo_unitario": 1000}],
                          "tercerizados": [{"servicio": "corte_vinilo_x", "cantidad": 2, "margen_pct": 50, "coordinacion_min": 30,
                                            "descripcion_cliente": "Corte de vinilo"}]}])
        it = res["items"][0]
        base = 14000 + 0.5 * 4800 + 0.5 * res["fijos_por_hora"]
        self.assertEqual(it["lineas"][1]["descripcion"], "Corte de vinilo")
        self.assertEqual(it["lineas"][1]["precio_unitario"], 39790)  # base / 0,5 redondeado hacia arriba
        self.assertAlmostEqual(it["lineas"][1]["precio_unitario"], base / 0.5, delta=10)
        self.assertAlmostEqual(it["rubros"]["tercerizado"], 14000)
        self.assertAlmostEqual(sum(it["rubros"].values()), res["total"], delta=0.01)

    def test_el_tercerizado_no_encarece_el_producto(self):
        base = {"descripcion": "Rotulado", "cantidad": 2, "materiales": [{"descripcion": "Vinilo", "costo_unitario": 1000}],
                "procesos": [{"nombre": "Depilado", "min_persona": 30}]}
        solo = self.calc([base])["items"][0]["lineas"][0]["precio_unitario"]
        con = dict(base, tercerizados=[{"servicio": "corte_vinilo_x", "cantidad": 2, "margen_pct": 50, "coordinacion_min": 45}])
        res = self.calc([con])["items"][0]
        self.assertEqual(res["lineas"][0]["precio_unitario"], solo)
        self.assertEqual(res["costo_unitario_produccion"], self.calc([base])["items"][0]["costo_unitario_produccion"])

    def test_minimo_del_proveedor(self):
        res = self.calc([{"descripcion": "x", "cantidad": 1, "tercerizados": [{"servicio": "corte_vinilo_x", "cantidad": 1, "margen_pct": 0}]}])
        self.assertAlmostEqual(res["items"][0]["rubros"]["tercerizado"], 12000)

    def test_item_solo_tercerizado_no_deja_linea_en_cero(self):
        res = self.calc([{"descripcion": "Corte", "cantidad": 1, "tercerizados": [{"servicio": "corte_vinilo_x", "cantidad": 3, "margen_pct": 50,
                                                                                    "descripcion_cliente": "Corte de vinilo 3 m"}]}])
        lineas = res["items"][0]["lineas"]
        self.assertEqual(len(lineas), 1)
        self.assertEqual(lineas[0]["descripcion"], "Corte de vinilo 3 m")
        self.assertEqual(lineas[0]["total"], 42000)

    def test_incluido_se_reparte_en_el_precio_unitario(self):
        res = self.calc([{"descripcion": "Producto", "cantidad": 10, "materiales": [{"descripcion": "algo", "costo_unitario": 100}],
                          "tercerizados": [{"descripcion": "Troquelado", "proveedor": "Y", "costo_total": 10000, "margen_pct": 50,
                                            "linea": "incluido"}]}])
        it = res["items"][0]
        self.assertEqual(len(it["lineas"]), 1)
        self.assertEqual(it["lineas"][0]["precio_unitario"], 2140)  # 1000/10/0,75 + 20000/10 = 2133,33 -> 2140
        self.assertAlmostEqual(it["rubros"]["tercerizado"], 10000)
        self.assertAlmostEqual(sum(it["rubros"].values()), res["total"], delta=0.01)

    def test_servicio_inexistente_avisa(self):
        res = self.calc([{"descripcion": "x", "cantidad": 1, "tercerizados": [{"servicio": "no_existe", "cantidad": 1}]}])
        self.assertTrue(any(a["nivel"] == "pendiente" and "no_existe" in a["texto"] for a in res["avisos"]))

    def test_margen_sin_parametro_usa_50_y_avisa(self):
        del self.d.c["parametros"]["margen_tercerizado"]
        res = self.calc([{"descripcion": "x", "cantidad": 1, "tercerizados": [{"descripcion": "Y", "costo_total": 1000}]}])
        self.assertAlmostEqual(res["items"][0]["lineas"][0]["margen_pct"], 50)
        self.assertTrue(any("sin configurar" in a["texto"] for a in res["avisos"]))

    def test_instalacion_vieja_recibe_el_parametro_nuevo_sin_perder_datos(self):
        pp = self.tmp / "parametros.json"
        viejo = json.loads(pp.read_text(encoding="utf-8"))
        del viejo["margen_tercerizado"]
        viejo["margen"]["valor"] = 31
        pp.write_text(json.dumps(viejo), encoding="utf-8")
        (self.tmp / "tercerizados.json").unlink()
        nuevos = ph.completar_datos(self.tmp)
        self.assertIn("parámetro margen_tercerizado", nuevos)
        self.assertIn("tercerizados.json", nuevos)
        d = ph.Datos(self.tmp)
        self.assertEqual(d.c["parametros"]["margen"]["valor"], 31)  # lo de Rocio no se pisa
        self.assertEqual(d.par("margen_tercerizado"), 50)
        self.assertEqual(ph.completar_datos(self.tmp), [])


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

    def test_datos_de_una_maquina_se_aplican_y_quedan_como_mercado(self):
        e = self.inv(id="plotter_corte", concepto="Plotter de corte 60 cm", tipo="maquina", unidad="$",
                     sugerido=900000, aplicar={"coleccion": "maquinas", "id": "plotter_sigmaster",
                                               "campos": {"recambio": 850000, "vida_meses": 60, "mant_mes": 6000, "horas_mes": 15}})
        self.assertEqual(ph.main(["mercado-guardar", e]), 0)
        m = ph.Datos(self.tmp / "datos").c["maquinas"]["plotter_sigmaster"]
        self.assertEqual((m["recambio"], m["vida_meses"], m["estado"]), (850000, 60, "mercado"))
        res = ph.Calculo(ph.Datos(self.tmp / "datos")).pedido({"items": [{"descripcion": "x", "cantidad": 1,
            "procesos": [{"nombre": "corte", "min_maquina": 60, "maquina": "plotter_sigmaster"}]}]})
        self.assertAlmostEqual(res["items"][0]["rubros"]["desgaste"], (850000 / 60 + 6000) / 15, delta=0.01)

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
