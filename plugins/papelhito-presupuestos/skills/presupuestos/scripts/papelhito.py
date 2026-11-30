#!/usr/bin/env python3
"""papelhito_ · motor de presupuestos.

Solo librería estándar de Python 3.8+. Uso:  py papelhito.py <comando> [...]

Comandos:
  check                         Verifica Python, carpeta de datos y navegador para PDF.
  init [--carpeta RUTA]         Crea la carpeta de datos con los valores iniciales.
  mostrar <coleccion>           Muestra insumos | maquinas | perfiles | procesos | fijos | parametros.
  guardar <coleccion> <id> k=v  Crea o actualiza un registro (anota la fecha). También: --archivo parche.json
  mercado-guardar <inv.json>    Guarda una investigación de mercado (con fuentes y fechas) y aplica el valor elegido.
  mercado-ver [texto]           Muestra las investigaciones de mercado guardadas y si están vencidas.
  pendientes                    Lista los datos sin confirmar o vacíos.
  calcular <pedido.json>        Calcula el pedido y muestra el desglose (no guarda nada).
  emitir <pedido.json>          Numera, calcula, guarda y genera PDF cliente, PDF interno y WhatsApp.
  estado <numero> <estado>      Cambia el estado: enviado | aceptado | rechazado | vencido.
  historial                     Lista los presupuestos emitidos.
  recetas                       Lista las recetas guardadas.
  receta-guardar <nombre> <item.json>   Guarda un ítem de pedido como receta reutilizable.
  receta-ver <nombre>           Muestra una receta (JSON) para usarla de base.
"""
import base64
import csv
import datetime as dt
import html
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

SKILL_DIR = Path(__file__).resolve().parent.parent
INICIALES = SKILL_DIR / "datos_iniciales"
PLANTILLAS = SKILL_DIR / "plantillas"
CONFIG = Path(os.environ.get("PAPELHITO_CONFIG", Path.home() / ".papelhito" / "config.json"))

COLECCIONES = {
    "insumos": "insumos.json",
    "maquinas": "maquinas.json",
    "perfiles": "perfiles_impresion.json",
    "procesos": "procesos.json",
    "fijos": "gastos_fijos.json",
    "parametros": "parametros.json",
    "mercado": "mercado.json",
    "tercerizados": "tercerizados.json",
}
OK_ESTADOS = {"confirmado", "medido"}
FORMATOS = {"A3": 2.0, "A4": 1.0, "A5": 0.5, "A6": 0.25, "CARTA": 1.007, "OFICIO": 1.19}
ESTADOS_PRESUPUESTO = {"borrador", "enviado", "aceptado", "rechazado", "vencido"}


class Error(Exception):
    pass


# ---------------------------------------------------------------- datos ----

def hoy():
    return dt.date.today().isoformat()


def leer_json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def escribir_json(p, data):
    p = Path(p)
    tmp = p.with_suffix(p.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, p)


def carpeta_datos(requerida=True):
    env = os.environ.get("PAPELHITO_DATOS")
    if env:
        return Path(env)
    if CONFIG.exists():
        return Path(leer_json(CONFIG)["carpeta_datos"])
    if requerida:
        raise Error("Todavía no hay carpeta de datos. Correr: init [--carpeta RUTA]")
    return None


def carpeta_por_defecto():
    home = Path.home()
    for nombre in ("Documents", "Documentos"):
        if (home / nombre).is_dir():
            return home / nombre / "Papelhito"
    return home / "Papelhito"


class Datos:
    def __init__(self, carpeta):
        self.carpeta = Path(carpeta)
        self.c = {}
        for k, fn in COLECCIONES.items():
            p = self.carpeta / fn
            self.c[k] = leer_json(p) if p.exists() else {}

    def guardar(self, col):
        escribir_json(self.carpeta / COLECCIONES[col], self.c[col])

    def par(self, k):
        x = self.c["parametros"].get(k)
        return None if x is None else x.get("valor")


# --------------------------------------------------------------- cálculo ---

def num(v):
    if v is None or v == "":
        return None
    return float(v)


def redondear_arriba(v, paso):
    if not paso:
        return round(v, 2)
    return math.ceil(round(v / paso, 6)) * paso


class Calculo:
    """Calcula un pedido. Todo el dinero en pesos, tiempos en minutos u horas según el nombre."""

    def __init__(self, datos):
        self.d = datos
        self.avisos = {}  # clave -> (texto, nivel)

    def aviso(self, clave, texto, nivel):
        # nivel: 'pendiente' (falta el dato: cuenta como $0) | 'estimado' | 'referencia'
        prev = self.avisos.get(clave)
        if prev and prev[1] == "pendiente":
            return
        self.avisos[clave] = (texto, nivel)

    def chequear_estado(self, clave, nombre, estado, reg=None):
        if estado not in OK_ESTADOS:
            if estado == "mercado" and reg:
                f = reg.get("fecha_consulta")
                try:
                    f = dt.date.fromisoformat(f).strftime("%d/%m/%Y")
                except Exception:
                    f = f or "fecha sin registrar"
                nombre += f" · referencia de mercado del {f}"
            self.aviso(clave, nombre, estado or "referencia")

    def parametro(self, k, defecto=None):
        x = self.d.c["parametros"].get(k)
        if x is None or x.get("valor") is None:
            self.aviso("par:" + k, f"Parámetro '{k}' sin cargar", "pendiente")
            return defecto
        self.chequear_estado("par:" + k, f"Parámetro: {x.get('nota', k).split('.')[0].split(':')[0]}", x.get("estado"), x)
        return x["valor"]

    # -- unitarios --
    def costo_insumo(self, iid):
        ins = self.d.c["insumos"].get(iid)
        if ins is None:
            self.aviso("ins:" + iid, f"Insumo '{iid}' no existe: cuenta como $0", "pendiente")
            return 0.0, 0.0, iid
        p, q = num(ins.get("precio")), num(ins.get("cantidad"))
        nombre = ins.get("nombre", iid)
        if p is None or not q:
            self.aviso("ins:" + iid, f"{nombre}: sin precio o cantidad, cuenta como $0", "pendiente")
            return 0.0, 0.0, nombre
        self.chequear_estado("ins:" + iid, nombre, ins.get("estado"), ins)
        merma = ins.get("merma_pct")
        if merma is None:
            merma = self.parametro("merma_pct", 0) or 0
        return p / q, float(merma), nombre

    def desgaste_hora(self, mid):
        if not mid:
            return 0.0
        m = self.d.c["maquinas"].get(mid)
        if m is None:
            self.aviso("maq:" + mid, f"Máquina '{mid}' no existe: desgaste $0", "pendiente")
            return 0.0
        r, v, h = num(m.get("recambio")), num(m.get("vida_meses")), num(m.get("horas_mes"))
        if r is None or not v or not h:
            self.aviso("maq:" + mid, f"Desgaste {m.get('nombre', mid)}: faltan recambio, vida o horas de uso, cuenta como $0", "pendiente")
            return 0.0
        self.chequear_estado("maq:" + mid, f"Desgaste {m.get('nombre', mid)}", m.get("estado"), m)
        return (r / v + (num(m.get("mant_mes")) or 0)) / h

    def tasa_fijos(self):
        total = 0.0
        for k, f in self.d.c["fijos"].items():
            if not f.get("incluir", True):
                continue
            if f.get("monto") is None:
                self.aviso("fij:" + k, f"Gasto fijo '{f.get('nombre', k)}' sin cargar: cuenta como $0", "pendiente")
                continue
            self.chequear_estado("fij:" + k, f"Gasto fijo: {f.get('nombre', k)}", f.get("estado"), f)
            total += float(f["monto"])
        horas = (self.parametro("horas_mes", 0) or 0) * (self.parametro("pct_vendible", 0) or 0) / 100
        if horas <= 0:
            self.aviso("par:horas", "Horas vendibles en 0: no se pueden repartir los gastos fijos", "pendiente")
            return total, 0.0
        return total, total / horas

    def margen_para(self, cantidad, aplicar_tramo):
        mg = (self.parametro("margen", 0) or 0) / 100
        if not aplicar_tramo:
            return mg, None
        piso = (self.parametro("margen_minimo", 0) or 0) / 100
        tramos = sorted(self.parametro("tramos_cantidad", []) or [])
        m, desde = mg, None
        for k, t in enumerate(tramos):
            if cantidad >= t:
                m, desde = mg - (mg - piso) * (k + 1) / len(tramos), t
        return max(m, piso), desde

    # -- procesos e impresiones --
    def sumar_procesos(self, lista, mult, acc):
        for pr in lista or []:
            cant = float(pr.get("cantidad", 1)) * mult
            if "proceso" in pr:
                base = self.d.c["procesos"].get(pr["proceso"])
                if base is None:
                    self.aviso("pro:" + pr["proceso"], f"Proceso '{pr['proceso']}' no existe: tiempo 0", "pendiente")
                    continue
                self.chequear_estado("pro:" + pr["proceso"], f"Tiempo: {base.get('nombre', pr['proceso'])}", base.get("estado"), base)
                datos = dict(base)
                datos.update({k: v for k, v in pr.items() if k in ("min_persona", "min_maquina", "maquina")})
            else:
                datos = pr
            mp = (num(datos.get("min_persona")) or 0) * cant
            mm = (num(datos.get("min_maquina")) or 0) * cant
            acc["min_persona"] += mp
            acc["min_maquina"] += mm
            acc["desgaste"] += mm / 60 * self.desgaste_hora(datos.get("maquina"))

    def sumar_impresiones(self, lista, mult, acc):
        for im in lista or []:
            pid = im.get("perfil")
            perfil = self.d.c["perfiles"].get(pid)
            if perfil is None:
                self.aviso("prf:" + str(pid), f"Perfil de impresión '{pid}' no existe: tinta $0", "pendiente")
                continue
            self.chequear_estado("prf:" + pid, f"Consumo de tinta {pid}", perfil.get("estado"), perfil)
            fmt = str(im.get("formato", "A4")).upper()
            area = num(im.get("factor_area")) or FORMATOS.get(fmt)
            if area is None:
                raise Error(f"Formato '{fmt}' desconocido: usar uno de {list(FORMATOS)} o poner factor_area")
            ml = (float(perfil["ml_por_a4"]) * area * float(im.get("caras", 1))
                  * float(im.get("fraccion", 1)) * (1 + float(im.get("desperdicio_pct", 0)) / 100))
            costo_ml, _, _ = self.costo_insumo(perfil["tinta"])
            acc["materiales"] += ml * costo_ml * mult
            acc["detalle_materiales"].append({"concepto": f"Tinta ({pid})", "cantidad": round(ml * mult, 4), "unidad": "ml", "costo": ml * costo_ml * mult})

    def sumar_materiales(self, lista, mult, acc):
        for m in lista or []:
            cant = float(m.get("cantidad", 1)) * mult
            if "insumo" in m:
                cu, merma, nombre = self.costo_insumo(m["insumo"])
                if m.get("merma_pct") is not None:
                    merma = float(m["merma_pct"])
            else:
                nombre = m.get("descripcion", "Material sin nombre")
                cu = num(m.get("costo_unitario"))
                merma = float(m.get("merma_pct", 0))
                if cu is None:
                    self.aviso("mat:" + nombre, f"{nombre}: sin costo, cuenta como $0", "pendiente")
                    cu = 0.0
                else:
                    self.aviso("mat:" + nombre, f"{nombre}: costo cargado a mano (no está en insumos)", "referencia")
            costo = cu * cant * (1 + merma / 100)
            acc["materiales"] += costo
            acc["detalle_materiales"].append({"concepto": nombre, "cantidad": round(cant, 4), "merma_pct": merma, "costo": costo})

    # -- tercerizados --
    def tercerizados(self, lista, h_ejec, tasa, paso):
        """Trabajos que hace un proveedor. Las cantidades son del pedido completo (no por unidad)."""
        out = []
        for t in lista or []:
            cant = float(t.get("cantidad", 1))
            sid = t.get("servicio")
            if sid:
                sv = self.d.c["tercerizados"].get(sid)
                if sv is None:
                    self.aviso("ter:" + sid, f"Servicio tercerizado '{sid}' no existe: cuenta como $0", "pendiente")
                    continue
                nombre = sv.get("nombre", sid)
                prov = t.get("proveedor") or sv.get("proveedor", "")
                precio = num(sv.get("precio"))
                if precio is None:
                    self.aviso("ter:" + sid, f"{nombre}: sin precio del proveedor, cuenta como $0", "pendiente")
                    costo = 0.0
                else:
                    self.chequear_estado("ter:" + sid, f"Tercerizado: {nombre}" + (f" ({prov})" if prov else ""), sv.get("estado"), sv)
                    costo = max(precio * cant, num(sv.get("minimo")) or 0)
            else:
                nombre = t.get("descripcion", "Trabajo tercerizado")
                prov = t.get("proveedor", "")
                costo = num(t.get("costo_total"))
                if costo is None:
                    self.aviso("ter:" + nombre, f"{nombre}: sin costo del proveedor, cuenta como $0", "pendiente")
                    costo = 0.0
                else:
                    self.aviso("ter:" + nombre, f"Tercerizado: {nombre}" + (f" ({prov})" if prov else "") + ": costo cargado a mano", "referencia")
            m = t.get("margen_pct")
            if m is None:
                m = self.parametro("margen_tercerizado", None)
                if m is None:
                    m = 50
                    self.aviso("par:margen_tercerizado_def", "Margen de tercerizados sin configurar: se usó 50% (sugerido)", "referencia")
            m = float(m) / 100
            if m >= 1:
                raise Error("El margen de un tercerizado tiene que ser menor a 100%")
            coord_min = float(t.get("coordinacion_min", 0) or 0)
            coord_costo = coord_min / 60 * h_ejec
            coord_fijos = coord_min / 60 * tasa
            base = costo + coord_costo + coord_fijos
            precio_venta = redondear_arriba(base / (1 - m), paso) if base > 0 else 0.0
            out.append({"descripcion": t.get("descripcion_cliente") or nombre, "nombre": nombre, "proveedor": prov,
                        "costo_proveedor": costo, "coord_costo": coord_costo, "coord_fijos": coord_fijos, "coord_min": coord_min,
                        "margen_pct": m * 100, "precio": precio_venta, "linea": t.get("linea", "aparte"), "base": base})
        return out

    # -- ítem --
    def item(self, it, idx):
        qty = int(it.get("cantidad", 1))
        if qty < 1:
            raise Error(f"Ítem {idx + 1}: la cantidad tiene que ser 1 o más")
        u = {"materiales": 0.0, "min_persona": 0.0, "min_maquina": 0.0, "desgaste": 0.0, "detalle_materiales": []}
        for comp in it.get("componentes", []):
            mult = float(comp.get("cantidad", 1))
            self.sumar_materiales(comp.get("materiales"), mult, u)
            self.sumar_impresiones(comp.get("impresiones"), mult, u)
            self.sumar_procesos(comp.get("procesos"), mult, u)
        self.sumar_materiales(it.get("materiales"), 1, u)
        self.sumar_impresiones(it.get("impresiones"), 1, u)
        self.sumar_procesos(it.get("procesos"), 1, u)

        h_ejec = self.parametro("hora_ejecucion", 0) or 0
        _, tasa = self.tasa_fijos()

        # por unidad -> por pedido
        r = {k: 0.0 for k in ("materiales", "tercerizado", "mano_obra", "diseno", "desgaste", "gastos_fijos", "traslado", "otros")}
        r["materiales"] = u["materiales"] * qty
        r["mano_obra"] = u["min_persona"] / 60 * h_ejec * qty
        r["desgaste"] = u["desgaste"] * qty
        horas_taller = (u["min_persona"] + u["min_maquina"]) / 60 * qty
        r["gastos_fijos"] = horas_taller * tasa

        prep_h = float(it.get("preparacion_min", 0)) / 60
        r["mano_obra"] += prep_h * h_ejec
        r["gastos_fijos"] += prep_h * tasa
        horas_persona = u["min_persona"] / 60 * qty + prep_h

        otros = sum(float(e.get("monto", 0)) for e in it.get("extras", []))
        r["otros"] = otros

        # diseño
        dis = it.get("diseno") or {}
        dis_h = float(dis.get("horas", 0) or 0)
        dis_costo = dis_fijos = 0.0
        modo = dis.get("modo", "incluido")
        if dis_h > 0:
            niveles = self.parametro("niveles_diseno", {}) or {}
            nivel = dis.get("nivel", "nuevo")
            if nivel not in niveles:
                raise Error(f"Nivel de diseño '{nivel}' desconocido: usar {list(niveles)}")
            dis_costo = dis_h * (self.parametro("hora_diseno", 0) or 0) * (1 + niveles[nivel] / 100)
            dis_fijos = dis_h * tasa
            horas_persona += dis_h
            if modo not in ("aparte", "incluido", "amortizado"):
                raise Error("diseno.modo tiene que ser aparte | incluido | amortizado")

        # en el lugar
        sit = it.get("en_sitio") or {}
        sit_h = float(sit.get("horas", 0) or 0)
        salidas = int(sit.get("salidas", 1 if sit_h > 0 else 0) or 0)
        sit_costo = sit_fijos = traslado = 0.0
        if sit_h > 0 or salidas > 0:
            rec = self.parametro("recargo_sitio_pct", 0) or 0
            sit_costo = sit_h * h_ejec * (1 + rec / 100)
            sit_fijos = sit_h * tasa
            cargo = self.parametro("cargo_salida", 0) or 0
            traslado = salidas * cargo
            horas_persona += sit_h

        # margen
        aplicar = bool(it.get("aplicar_tramo", False))
        m, desde = self.margen_para(qty, aplicar)
        mg_normal, _ = self.margen_para(qty, False)
        if m >= 1:
            raise Error("El margen tiene que ser menor a 100%")
        paso = self.parametro("redondeo", 0) or 0

        lineas = []
        ters = self.tercerizados(it.get("tercerizados"), h_ejec, tasa, paso)
        for t in ters:
            if t["linea"] not in ("aparte", "incluido"):
                raise Error("tercerizados[].linea tiene que ser aparte | incluido")
            horas_persona += t["coord_min"] / 60
        incl = [t for t in ters if t["linea"] == "incluido"]
        apar = [t for t in ters if t["linea"] == "aparte"]
        incl_precio = sum(t["precio"] for t in incl)
        incl_costo = sum(t["base"] for t in incl)
        # producto: costo de producción + diseño incluido/amortizado
        costo_prod = r["materiales"] + r["mano_obra"] + r["desgaste"] + r["gastos_fijos"] + r["otros"]
        dis_en_producto = 0.0
        dis_pendiente_amortizar = 0.0
        if dis_h > 0 and modo == "incluido":
            dis_en_producto = dis_costo + dis_fijos
        elif dis_h > 0 and modo == "amortizado":
            n = int(dis.get("unidades_amortizacion") or 0)
            if n < 1:
                raise Error("Diseño amortizado: falta unidades_amortizacion")
            frac = min(1.0, qty / n)
            dis_en_producto = (dis_costo + dis_fijos) * frac
            dis_pendiente_amortizar = (dis_costo + dis_fijos) - dis_en_producto
        # repartir diseño en rubros (trabajo de diseño y su parte de fijos)
        if dis_en_producto:
            parte = dis_en_producto / (dis_costo + dis_fijos)
            r["diseno"] += dis_costo * parte
            r["gastos_fijos"] += dis_fijos * parte
        costo_prod += dis_en_producto
        # los tercerizados (su costo y la coordinación) se suman a los rubros DESPUÉS de fijar el costo del producto,
        # porque tienen su propia línea o su propio precio y no deben encarecer el producto
        for t in ters:
            r["tercerizado"] += t["costo_proveedor"]
            r["mano_obra"] += t["coord_costo"]
            r["gastos_fijos"] += t["coord_fijos"]
        pu_sin = costo_prod / qty / (1 - m)
        pu_sin_total = pu_sin + incl_precio / qty
        pu = redondear_arriba(pu_sin_total, paso)
        sin_producto = costo_prod == 0 and incl_precio == 0 and (apar or (dis_h > 0 and modo == "aparte") or sit_h > 0)
        if not sin_producto:
            lineas.append({"descripcion": it["descripcion"], "cantidad": qty, "precio_unitario": pu, "total": pu * qty,
                           "costo": costo_prod + incl_costo, "margen_pct": m * 100})
        for t in apar:
            lineas.append({"descripcion": t["descripcion"], "cantidad": 1, "precio_unitario": t["precio"], "total": t["precio"],
                           "costo": t["base"], "margen_pct": t["margen_pct"]})

        if dis_h > 0 and modo == "aparte":
            c = dis_costo + dis_fijos
            r["diseno"] += dis_costo
            r["gastos_fijos"] += dis_fijos
            p = redondear_arriba(c / (1 - mg_normal), paso)
            lineas.append({"descripcion": dis.get("descripcion") or "Diseño", "cantidad": 1, "precio_unitario": p, "total": p,
                           "costo": c, "margen_pct": mg_normal * 100})
        if sit_h > 0:
            c = sit_costo + sit_fijos
            r["mano_obra"] += sit_costo
            r["gastos_fijos"] += sit_fijos
            p = redondear_arriba(c / (1 - mg_normal), paso)
            lineas.append({"descripcion": sit.get("descripcion") or "Colocación en el lugar", "cantidad": 1, "precio_unitario": p,
                           "total": p, "costo": c, "margen_pct": mg_normal * 100})
        if salidas > 0:
            r["traslado"] = traslado
            lineas.append({"descripcion": f"Traslado ({salidas} salida{'s' if salidas > 1 else ''})", "cantidad": salidas,
                           "precio_unitario": traslado / salidas, "total": traslado, "costo": traslado, "margen_pct": 0.0})

        total = sum(l["total"] for l in lineas)
        costo_total = sum(r.values())
        r["ganancia"] = total - costo_total
        return {
            "descripcion": it["descripcion"],
            "cantidad": qty,
            "lineas": lineas,
            "rubros": r,
            "costo_total": costo_total,
            "total": total,
            "costo_unitario_produccion": (costo_prod + incl_costo) / qty,
            "precio_unitario_sin_redondeo": pu_sin_total,
            "tercerizados": ters,
            "margen_pct": m * 100,
            "tramo_desde": desde,
            "por_unidad": {"materiales": u["materiales"], "min_persona": u["min_persona"], "min_maquina": u["min_maquina"],
                           "desgaste": u["desgaste"]},
            "horas_persona": horas_persona,
            "horas_maquina": u["min_maquina"] / 60 * qty,
            "detalle_materiales_por_unidad": u["detalle_materiales"],
            "diseno_pendiente_amortizar": dis_pendiente_amortizar,
        }

    def pedido(self, ped):
        if not ped.get("items"):
            raise Error("El pedido no tiene ítems")
        total_fijos, tasa = self.tasa_fijos()
        items = [self.item(it, i) for i, it in enumerate(ped["items"])]
        rubros = {}
        for it in items:
            for k, v in it["rubros"].items():
                rubros[k] = rubros.get(k, 0.0) + v
        orden = {"pendiente": 0, "estimado": 1, "mercado": 2, "referencia": 3}
        avisos = sorted(({"texto": t, "nivel": n} for t, n in self.avisos.values()), key=lambda a: (orden.get(a["nivel"], 3), a["texto"]))
        return {
            "fecha": hoy(),
            "items": items,
            "rubros": rubros,
            "total": sum(i["total"] for i in items),
            "costo_total": sum(i["costo_total"] for i in items),
            "gastos_fijos_mes": total_fijos,
            "fijos_por_hora": tasa,
            "avisos": avisos,
        }


# --------------------------------------------------------------- formato ---

def pesos(v, dec=0):
    s = f"{abs(v):,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("-$" if v < 0 else "$") + s


RUBROS = [
    ("materiales", "Materiales"),
    ("tercerizado", "Tercerizado (proveedores)"),
    ("mano_obra", "Mano de obra"),
    ("diseno", "Diseño"),
    ("desgaste", "Fondo de máquinas (desgaste)"),
    ("gastos_fijos", "Gastos fijos"),
    ("traslado", "Traslado"),
    ("otros", "Otros (envío, embalaje…)"),
    ("ganancia", "Ganancia"),
]


def resumen_texto(res):
    out = []
    for it in res["items"]:
        out.append(f"■ {it['descripcion']} × {it['cantidad']}")
        pu = it["por_unidad"]
        out.append(f"  Por unidad: materiales {pesos(pu['materiales'], 2)} · persona {pu['min_persona']:g} min · máquina {pu['min_maquina']:g} min")
        out.append(f"  Costo de producción por unidad: {pesos(it['costo_unitario_produccion'], 2)}")
        tramo = f" (tramo desde {it['tramo_desde']} u.)" if it["tramo_desde"] else ""
        out.append(f"  Margen aplicado: {it['margen_pct']:.2f}%{tramo}")
        for l in it["lineas"]:
            out.append(f"   - {l['descripcion']}: {l['cantidad']} × {pesos(l['precio_unitario'])} = {pesos(l['total'])}")
        if it["diseno_pendiente_amortizar"] > 0.5:
            out.append(f"  Diseño que queda por recuperar en próximas ventas: {pesos(it['diseno_pendiente_amortizar'])}")
    out.append("")
    out.append(f"TOTAL AL CLIENTE: {pesos(res['total'])}    COSTO TOTAL: {pesos(res['costo_total'])}")
    out.append("A dónde va la plata:")
    for k, nombre in RUBROS:
        v = res["rubros"].get(k, 0)
        if abs(v) >= 0.5:
            pct = v / res["total"] * 100 if res["total"] else 0
            out.append(f"  {nombre:<32} {pesos(v):>14}  {pct:5.1f}%")
    out.append(f"Gastos fijos: {pesos(res['gastos_fijos_mes'])}/mes → {pesos(res['fijos_por_hora'], 2)} por hora de taller")
    if res["avisos"]:
        out.append("")
        out.append("Datos no firmes:")
        for a in res["avisos"]:
            out.append(f"  [{a['nivel']}] {a['texto']}")
    return "\n".join(out)


# -------------------------------------------------------------- render ----

def logo_data_uri():
    p = PLANTILLAS / "logo.jpg"
    return "data:image/jpeg;base64," + base64.b64encode(p.read_bytes()).decode()


def fecha_larga(iso):
    meses = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
    d = dt.date.fromisoformat(iso)
    return f"{d.day} de {meses[d.month - 1]} de {d.year}"


def plantilla(nombre, valores):
    from string import Template
    t = Template((PLANTILLAS / nombre).read_text(encoding="utf-8"))
    return t.substitute(valores)


def html_cliente(num, ped, res):
    e = html.escape
    filas = []
    for it in res["items"]:
        for l in it["lineas"]:
            filas.append(f"<tr><td>{e(l['descripcion'])}</td><td class='n'>{l['cantidad']}</td>"
                         f"<td class='n'>{pesos(l['precio_unitario'])}</td><td class='n'>{pesos(l['total'])}</td></tr>")
    cond = ped.get("condiciones", {})
    validez = int(cond.get("validez_dias", 7))
    vence = (dt.date.fromisoformat(res["fecha"]) + dt.timedelta(days=validez)).isoformat()
    conds = [f"Validez: {validez} días (hasta el {fecha_larga(vence)}). Pasado ese plazo se recotiza con precios vigentes."]
    if cond.get("pago"):
        conds.append(f"Forma de pago: {cond['pago']}.")
    if cond.get("facturacion"):
        conds.append(f"Facturación: {cond['facturacion']}.")
    if cond.get("entrega"):
        conds.append(f"Entrega: {cond['entrega']}.")
    for n in cond.get("notas", []) if isinstance(cond.get("notas"), list) else ([cond["notas"]] if cond.get("notas") else []):
        conds.append(n)
    cli = ped.get("cliente", {})
    return plantilla("cliente.html", {
        "numero": e(num),
        "fecha": fecha_larga(res["fecha"]),
        "logo": logo_data_uri(),
        "cliente": e(cli.get("nombre", "")),
        "contacto": e(cli.get("contacto", "")),
        "filas": "\n".join(filas),
        "total": pesos(res["total"]),
        "condiciones": "\n".join(f"<li>{e(c)}</li>" for c in conds),
        "leyenda_precio": "Precios finales en pesos argentinos.",
    })


COLORES = {"materiales": "#7E6B8F", "tercerizado": "#5B7FA6", "mano_obra": "#A493B4", "diseno": "#C9A66B", "desgaste": "#6B8F84",
           "gastos_fijos": "#B4B0BA", "traslado": "#8F7E6B", "otros": "#D8CFE0", "ganancia": "#1F7A5C"}


def html_interno(num, ped, res):
    e = html.escape
    total = res["total"] or 1
    barra, leyenda, filas_r = [], [], []
    for k, nombre in RUBROS:
        v = res["rubros"].get(k, 0)
        if abs(v) < 0.5:
            continue
        pct = v / total * 100
        if v > 0:
            barra.append(f"<span style='width:{pct:.3f}%;background:{COLORES[k]}' title='{e(nombre)}'></span>")
        leyenda.append(f"<li><i style='background:{COLORES[k]}'></i>{e(nombre)} <b>{pct:.1f}%</b></li>")
        filas_r.append(f"<tr{' class=gan' if k == 'ganancia' else ''}><td>{e(nombre)}</td><td class='n'>{pesos(v)}</td><td class='n'>{pct:.1f}%</td></tr>")
    bloques = []
    for it in res["items"]:
        pu = it["por_unidad"]
        mats = "".join(f"<tr><td>{e(m['concepto'])}</td><td class='n'>{m['cantidad']:g}</td><td class='n'>{pesos(m['costo'], 2)}</td></tr>"
                       for m in it["detalle_materiales_por_unidad"])
        rub = "".join(f"<tr><td>{e(n)}</td><td class='n'>{pesos(it['rubros'].get(k, 0))}</td></tr>" for k, n in RUBROS if abs(it['rubros'].get(k, 0)) >= 0.5)
        tramo = f" · tramo desde {it['tramo_desde']} u." if it["tramo_desde"] else ""
        extra = ""
        if it["tercerizados"]:
            filas_t = "".join(
                f"<tr><td>{e(t['nombre'])}</td><td>{e(t['proveedor'] or '—')}</td><td class='n'>{pesos(t['costo_proveedor'])}</td>"
                f"<td class='n'>{t['margen_pct']:.0f}%</td><td class='n'>{pesos(t['precio'])}</td></tr>" for t in it["tercerizados"])
            extra += ("<table style='margin-top:8px'><thead><tr><th>Tercerizado</th><th>Proveedor</th><th class='n'>Costo proveedor</th>"
                      f"<th class='n'>Margen</th><th class='n'>Precio</th></tr></thead><tbody>{filas_t}</tbody></table>")
        if it["diseno_pendiente_amortizar"] > 0.5:
            extra += f"<p class='nota'>Diseño que queda por recuperar en próximas ventas: <b>{pesos(it['diseno_pendiente_amortizar'])}</b></p>"
        bloques.append(f"""
<section class="item"><h3>{e(it['descripcion'])} <small>× {it['cantidad']}</small></h3>
<p class="kpis"><span>Costo de producción por unidad <b>{pesos(it['costo_unitario_produccion'], 2)}</b></span>
<span>Margen <b>{it['margen_pct']:.1f}%</b>{tramo}</span>
<span>Persona <b>{it['horas_persona']:.2f} h</b></span><span>Máquina <b>{it['horas_maquina']:.2f} h</b></span></p>
<div class="dos"><table><thead><tr><th>Materiales por unidad</th><th class='n'>Cant.</th><th class='n'>Costo</th></tr></thead><tbody>{mats or '<tr><td colspan=3>—</td></tr>'}</tbody>
<tfoot><tr><td>Total materiales por unidad</td><td></td><td class='n'>{pesos(pu['materiales'], 2)}</td></tr></tfoot></table>
<table><thead><tr><th>Rubros del ítem</th><th class='n'>Monto</th></tr></thead><tbody>{rub}</tbody></table></div>{extra}</section>""")
    fuertes = [a for a in res["avisos"] if a["nivel"] != "referencia"]
    refs = [a["texto"] for a in res["avisos"] if a["nivel"] == "referencia"]
    avisos = "".join(f"<li><span class='tag {a['nivel']}'>{e(a['nivel'])}</span>{e(a['texto'])}</li>" for a in fuertes)
    referencias = (f"<p class='refs'><span class='tag referencia'>referencia</span>{len(refs)} valores tomados como referencia, "
                   f"todavía sin confirmar: {e('; '.join(refs))}.</p>") if refs else ""
    cli = ped.get("cliente", {})
    return plantilla("interno.html", {
        "numero": e(num),
        "fecha": fecha_larga(res["fecha"]),
        "logo": logo_data_uri(),
        "cliente": e(cli.get("nombre", "")),
        "total": pesos(res["total"]),
        "costo": pesos(res["costo_total"]),
        "ganancia": pesos(res["rubros"].get("ganancia", 0)),
        "barra": "".join(barra),
        "leyenda": "".join(leyenda),
        "filas_rubros": "".join(filas_r),
        "items": "".join(bloques),
        "fijos_mes": pesos(res["gastos_fijos_mes"]),
        "fijos_hora": pesos(res["fijos_por_hora"], 2),
        "avisos": avisos or ("<li>Sin datos pendientes ni estimados.</li>" if refs else "<li>Todos los datos usados están confirmados.</li>"),
        "referencias": referencias,
    })


def texto_whatsapp(num, ped, res):
    cli = ped.get("cliente", {}).get("nombre")
    out = [f"¡Hola{(' ' + cli) if cli else ''}! Te paso el presupuesto *{num}* de Papelhito:", ""]
    for it in res["items"]:
        for l in it["lineas"]:
            if l["cantidad"] > 1:
                out.append(f"• {l['descripcion']}: {l['cantidad']} × {pesos(l['precio_unitario'])} = {pesos(l['total'])}")
            else:
                out.append(f"• {l['descripcion']}: {pesos(l['total'])}")
    out += ["", f"*Total: {pesos(res['total'])}*"]
    cond = ped.get("condiciones", {})
    out.append(f"Validez: {int(cond.get('validez_dias', 7))} días.")
    if cond.get("pago"):
        out.append(f"Pago: {cond['pago']}.")
    if cond.get("facturacion"):
        out.append(f"{cond['facturacion']}.")
    out += ["", "Te adjunto el PDF con el detalle. ¡Cualquier duda me escribís!"]
    return "\n".join(out)


def buscar_navegador():
    cand = []
    for var in ("PROGRAMFILES(X86)", "PROGRAMFILES", "LOCALAPPDATA"):
        base = os.environ.get(var)
        if base:
            cand.append(Path(base) / "Microsoft/Edge/Application/msedge.exe")
            cand.append(Path(base) / "Google/Chrome/Application/chrome.exe")
    cand += [Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"),
             Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")]
    for c in cand:
        if c.exists():
            return str(c)
    for n in ("msedge", "microsoft-edge", "google-chrome", "chromium", "chromium-browser", "chrome"):
        w = shutil.which(n)
        if w:
            return w
    return None


def html_a_pdf(html_path, pdf_path):
    nav = buscar_navegador()
    if not nav:
        return False, "No encontré Edge ni Chrome: quedó el HTML (se puede abrir e imprimir a PDF)."
    perfil = tempfile.mkdtemp(prefix="papelhito_nav_")
    cmd = [nav, "--headless", "--disable-gpu", "--no-first-run", f"--user-data-dir={perfil}",
           "--no-pdf-header-footer", "--print-to-pdf-no-header", f"--print-to-pdf={pdf_path}", Path(html_path).resolve().as_uri()]
    if sys.platform.startswith("linux") and os.geteuid() == 0:
        cmd.insert(1, "--no-sandbox")
    try:
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
    except Exception as ex:  # noqa
        return False, f"Falló el navegador al generar el PDF ({ex}); quedó el HTML."
    finally:
        shutil.rmtree(perfil, ignore_errors=True)
    if Path(pdf_path).exists() and Path(pdf_path).stat().st_size > 0:
        return True, ""
    return False, "El navegador no generó el PDF; quedó el HTML."


# ------------------------------------------------------------ comandos ----

def parse_valor(v):
    try:
        return json.loads(v)
    except Exception:
        return v


def completar_datos(carpeta):
    """Agrega archivos y parámetros nuevos del plugin sin tocar nada de lo que Rocio ya cargó."""
    nuevos = []
    for fn in COLECCIONES.values():
        if not (carpeta / fn).exists() and (INICIALES / fn).exists():
            shutil.copy(INICIALES / fn, carpeta / fn)
            nuevos.append(fn)
    pp = carpeta / "parametros.json"
    if pp.exists():
        actual, base = leer_json(pp), leer_json(INICIALES / "parametros.json")
        agregados = [k for k in base if k not in actual]
        if agregados:
            for k in agregados:
                actual[k] = base[k]
            escribir_json(pp, actual)
            nuevos += [f"parámetro {k}" for k in agregados]
    return nuevos


def cmd_check(args):
    print(f"Python {sys.version.split()[0]}: OK")
    c = carpeta_datos(requerida=False)
    if c and c.exists():
        print(f"Carpeta de datos: {c}")
        nuevos = completar_datos(c)
        print("Archivos de datos: OK" if not nuevos else "Se agregaron datos nuevos del plugin: " + ", ".join(nuevos)
              + " (revisar los pendientes con Rocio)")
    else:
        print("Carpeta de datos: NO CONFIGURADA → hacer la puesta en marcha (init)")
    nav = buscar_navegador()
    print(f"Navegador para PDF: {nav or 'NO ENCONTRADO (los presupuestos quedarán en HTML)'}")


def cmd_init(args):
    carpeta = None
    if "--carpeta" in args:
        carpeta = Path(args[args.index("--carpeta") + 1]).expanduser()
    carpeta = (carpeta or carpeta_datos(requerida=False) or carpeta_por_defecto()).resolve()
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / "presupuestos").mkdir(exist_ok=True)
    (carpeta / "recetas").mkdir(exist_ok=True)
    (carpeta / "borradores").mkdir(exist_ok=True)
    creados = []
    for fn in COLECCIONES.values():
        if not (carpeta / fn).exists():
            shutil.copy(INICIALES / fn, carpeta / fn)
            creados.append(fn)
    rec_ini = INICIALES / "recetas"
    if rec_ini.is_dir():
        for r in rec_ini.glob("*.json"):
            if not (carpeta / "recetas" / r.name).exists():
                shutil.copy(r, carpeta / "recetas" / r.name)
                creados.append("recetas/" + r.name)
    creados += completar_datos(carpeta)
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    escribir_json(CONFIG, {"carpeta_datos": str(carpeta)})
    print(f"Carpeta de datos: {carpeta}")
    print("Creados: " + (", ".join(creados) if creados else "nada (ya existían, no se tocó nada)"))


def nombre_col(c):
    if c not in COLECCIONES:
        raise Error(f"Colección '{c}' desconocida: usar {list(COLECCIONES)}")
    return c


def cmd_mostrar(args):
    col = nombre_col(args[0])
    d = Datos(carpeta_datos())
    print(json.dumps(d.c[col], ensure_ascii=False, indent=1))


def cmd_guardar(args):
    if len(args) < 3:
        raise Error("Uso: guardar <coleccion> <id> campo=valor [campo=valor...]")
    col, rid = nombre_col(args[0]), args[1]
    d = Datos(carpeta_datos())
    reg = d.c[col].get(rid)
    nuevo = reg is None
    reg = reg or {}
    cambios = []
    pares = []
    resto = args[2:]
    if "--archivo" in resto:
        i = resto.index("--archivo")
        parche = leer_json(resto[i + 1])
        if not isinstance(parche, dict):
            raise Error("El archivo de --archivo tiene que ser un objeto JSON con campo: valor")
        pares += list(parche.items())
        resto = resto[:i] + resto[i + 2:]
    for kv in resto:
        if "=" not in kv:
            raise Error(f"'{kv}' no es campo=valor")
        k, v = kv.split("=", 1)
        pares.append((k, parse_valor(v)))
    for k, v in pares:
        antes = reg.get(k)
        reg[k] = v
        cambios.append(f"{k}: {antes!r} → {reg[k]!r}")
    reg["actualizado"] = hoy()
    d.c[col][rid] = reg
    d.guardar(col)
    print(("Creado " if nuevo else "Actualizado ") + f"{col}/{rid}")
    for c in cambios:
        print("  " + c)


def cmd_pendientes(args):
    d = Datos(carpeta_datos())
    for col, regs in d.c.items():
        if col == "mercado":
            continue
        for rid, r in regs.items():
            est = r.get("estado")
            vacio = [k for k in ("precio", "cantidad", "monto", "valor", "recambio", "vida_meses", "horas_mes", "ml_por_a4") if k in r and r[k] is None]
            if est not in OK_ESTADOS or vacio:
                nom = r.get("nombre") or r.get("nota") or rid
                print(f"[{col}] {rid} · {est}{' · vacío: ' + ', '.join(vacio) if vacio else ''} · {nom}")


def cargar_pedido(p):
    return leer_json(p)


def cmd_calcular(args):
    d = Datos(carpeta_datos())
    ped = cargar_pedido(args[0])
    res = Calculo(d).pedido(ped)
    if "--json" in args:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        print(resumen_texto(res))


def registro_path(carpeta):
    return carpeta / "presupuestos" / "registro.csv"


CAMPOS_REG = ["numero", "fecha", "cliente", "descripcion", "total", "costo", "ganancia", "estado", "actualizado"]


def leer_registro(carpeta):
    p = registro_path(carpeta)
    if not p.exists():
        return []
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def escribir_registro(carpeta, filas):
    p = registro_path(carpeta)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS_REG, delimiter=";")
        w.writeheader()
        w.writerows(filas)


def proximo_numero(filas, anio):
    pref = f"P-{anio}-"
    usados = [int(r["numero"][len(pref):]) for r in filas if r["numero"].startswith(pref)]
    return f"{pref}{(max(usados) + 1 if usados else 1):03d}"


def cmd_emitir(args):
    carpeta = carpeta_datos()
    d = Datos(carpeta)
    ped = cargar_pedido(args[0])
    res = Calculo(d).pedido(ped)
    filas = leer_registro(carpeta)
    num = proximo_numero(filas, dt.date.today().year)
    dest = carpeta / "presupuestos" / num
    dest.mkdir(parents=True, exist_ok=False)
    escribir_json(dest / "pedido.json", ped)
    escribir_json(dest / "calculo.json", res)
    (dest / "whatsapp.txt").write_text(texto_whatsapp(num, ped, res), encoding="utf-8")
    msgs = []
    for nombre, fn in (("cliente", html_cliente), ("interno", html_interno)):
        h = dest / f"{num}_{nombre}.html"
        h.write_text(fn(num, ped, res), encoding="utf-8")
        ok, msg = html_a_pdf(h, dest / f"{num}_{nombre}.pdf")
        if ok:
            h.unlink()
        else:
            msgs.append(f"{nombre}: {msg}")
    descripcion = " + ".join(f"{i['cantidad']} {i['descripcion']}" for i in res["items"])
    filas.append({"numero": num, "fecha": res["fecha"], "cliente": ped.get("cliente", {}).get("nombre", ""),
                  "descripcion": descripcion, "total": round(res["total"]), "costo": round(res["costo_total"]),
                  "ganancia": round(res["rubros"].get("ganancia", 0)), "estado": "borrador", "actualizado": hoy()})
    escribir_registro(carpeta, filas)
    print(f"Presupuesto {num} guardado en: {dest}")
    for f in sorted(dest.iterdir()):
        print(f"  {f.name}")
    for m in msgs:
        print("AVISO " + m)
    print()
    print(resumen_texto(res))
    print()
    print("--- Texto para WhatsApp ---")
    print(texto_whatsapp(num, ped, res))


def cmd_estado(args):
    num, est = args[0], args[1].lower()
    if est not in ESTADOS_PRESUPUESTO:
        raise Error(f"Estado inválido: usar {sorted(ESTADOS_PRESUPUESTO)}")
    carpeta = carpeta_datos()
    filas = leer_registro(carpeta)
    for r in filas:
        if r["numero"] == num:
            r["estado"], r["actualizado"] = est, hoy()
            escribir_registro(carpeta, filas)
            print(f"{num} → {est}")
            return
    raise Error(f"No encontré el presupuesto {num}")


def cmd_historial(args):
    filas = leer_registro(carpeta_datos())
    if not filas:
        print("Todavía no hay presupuestos emitidos.")
    for r in filas:
        print(f"{r['numero']} · {r['fecha']} · {r['estado']:<9} · {pesos(float(r['total'])):>12} · {r['cliente']} · {r['descripcion']}")


def cmd_recetas(args):
    rdir = carpeta_datos() / "recetas"
    lst = sorted(rdir.glob("*.json")) if rdir.exists() else []
    if not lst:
        print("No hay recetas guardadas.")
    for p in lst:
        r = leer_json(p)
        print(f"{p.stem} · {r.get('descripcion', '')}")


def cmd_receta_guardar(args):
    nombre, src = args[0], Path(args[1])
    item = leer_json(src)
    if "items" in item:
        idx = int(args[args.index("--item") + 1]) if "--item" in args else 0
        item = item["items"][idx]
    rdir = carpeta_datos() / "recetas"
    rdir.mkdir(exist_ok=True)
    item["_guardada"] = hoy()
    escribir_json(rdir / f"{nombre}.json", item)
    print(f"Receta guardada: {nombre}")


def cmd_receta_ver(args):
    p = carpeta_datos() / "recetas" / f"{args[0]}.json"
    if not p.exists():
        raise Error(f"No existe la receta '{args[0]}'")
    print(p.read_text(encoding="utf-8"))


VIGENCIA_MERCADO_DIAS = 30
TIPOS_MERCADO = {"insumo", "tiempo", "tarifa", "precio_venta", "maquina"}


def edad_dias(iso):
    try:
        return (dt.date.today() - dt.date.fromisoformat(iso)).days
    except Exception:
        return None


def cmd_mercado_guardar(args):
    """Guarda una investigación de mercado y, si trae 'aplicar', actualiza el dato ya confirmado por Rocio."""
    e = leer_json(args[0])
    for k in ("id", "concepto", "tipo", "sugerido", "fuentes"):
        if k not in e:
            raise Error(f"Falta el campo '{k}' en la investigación")
    if e["tipo"] not in TIPOS_MERCADO:
        raise Error(f"tipo inválido: usar {sorted(TIPOS_MERCADO)}")
    if not e["fuentes"]:
        raise Error("Sin fuentes no se guarda: hace falta al menos una con url y fecha")
    for f in e["fuentes"]:
        if not f.get("url") or not f.get("fecha"):
            raise Error("Cada fuente necesita url y fecha (la del precio o la de la consulta)")
    e["consultado"] = hoy()
    d = Datos(carpeta_datos())
    d.c["mercado"][e["id"]] = e
    d.guardar("mercado")
    print(f"Investigación guardada: mercado/{e['id']} ({len(e['fuentes'])} fuentes)")
    ap = e.get("aplicar")
    if ap:
        col, rid = nombre_col(ap["coleccion"]), ap["id"]
        if col == "mercado":
            raise Error("No se puede aplicar sobre 'mercado'")
        reg = d.c[col].get(rid) or {}
        for k, v in ap["campos"].items():
            print(f"  {col}/{rid}.{k}: {reg.get(k)!r} → {v!r}")
            reg[k] = v
        reg.update({"estado": "mercado", "fecha_consulta": e["consultado"], "ref_mercado": e["id"], "actualizado": hoy()})
        d.c[col][rid] = reg
        d.guardar(col)
        print(f"  Quedó marcado como 'mercado'. Pasa a 'confirmado' cuando Rocio lo verifique con su proveedor real.")


def cmd_mercado_ver(args):
    d = Datos(carpeta_datos())
    filtro = " ".join(args).lower()
    hallado = False
    for mid, e in d.c["mercado"].items():
        if filtro and filtro not in (mid + " " + e.get("concepto", "")).lower():
            continue
        hallado = True
        edad = edad_dias(e.get("consultado", ""))
        vig = "" if edad is None or edad <= VIGENCIA_MERCADO_DIAS else f" · VENCIDA (hace {edad} días, conviene volver a buscar)"
        rango = e.get("rango") or {}
        print(f"{mid} · {e.get('concepto')} · sugerido {e.get('sugerido')} {e.get('unidad', '')}"
              f" · rango {rango.get('min')}–{rango.get('max')} · consultado {e.get('consultado')}{vig}")
        for f in e["fuentes"]:
            print(f"   - {f.get('titulo', f['url'])} ({f['fecha']}): {f.get('dato', '')} {f['url']}")
        if e.get("justificacion"):
            print(f"   Justificación: {e['justificacion']}")
    if not hallado:
        print("No hay investigaciones de mercado guardadas" + (f" que coincidan con '{filtro}'." if filtro else "."))


COMANDOS = {
    "check": cmd_check, "init": cmd_init, "mostrar": cmd_mostrar, "guardar": cmd_guardar, "pendientes": cmd_pendientes,
    "calcular": cmd_calcular, "emitir": cmd_emitir, "estado": cmd_estado, "historial": cmd_historial,
    "mercado-guardar": cmd_mercado_guardar, "mercado-ver": cmd_mercado_ver, "recetas": cmd_recetas, "receta-guardar": cmd_receta_guardar, "receta-ver": cmd_receta_ver,
}


def main(argv):
    if not argv or argv[0] in ("-h", "--help", "ayuda") or argv[0] not in COMANDOS:
        print(__doc__)
        return 0 if argv and argv[0] in ("-h", "--help", "ayuda") else 2
    try:
        COMANDOS[argv[0]](argv[1:])
        return 0
    except (Error, IndexError, FileNotFoundError, json.JSONDecodeError) as ex:
        print(f"ERROR: {ex}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
