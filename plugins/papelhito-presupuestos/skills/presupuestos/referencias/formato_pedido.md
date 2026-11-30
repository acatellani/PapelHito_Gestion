# Formato del pedido (pedido.json)

Todas las cantidades de materiales, impresiones y procesos van **por unidad del ítem**. El script multiplica por `cantidad`.

```json
{
  "cliente": {"nombre": "Café La Esquina", "contacto": "Laura · 11 5555-1234"},
  "items": [
    {
      "descripcion": "Agenda 2027 A5 tapa dura",      // así lo ve el cliente
      "cantidad": 50,
      "componentes": [                                  // opcional; ordena el relevamiento
        {
          "nombre": "Tapa y contratapa",
          "cantidad": 1,                                // multiplica todo lo del componente
          "materiales": [
            {"insumo": "foto_arjet_115_a4", "cantidad": 2},
            {"insumo": "film_laminado_330", "cantidad": 0.46, "merma_pct": 10},
            {"descripcion": "Cinta de raso", "costo_unitario": 120, "cantidad": 1}   // material sin cargar en insumos
          ],
          "impresiones": [
            {"perfil": "l3210_foto_color_plena", "caras": 2, "formato": "A4"}
          ],
          "procesos": [
            {"proceso": "laminar_a4", "cantidad": 2},
            {"nombre": "Pegar tapa", "min_persona": 3}                              // proceso de una sola vez
          ]
        }
      ],
      "materiales": [], "impresiones": [], "procesos": [],   // también se pueden poner a nivel ítem
      "preparacion_min": 20,              // tiempo de persona una sola vez para todo el pedido (archivos, calibrar)
      "diseno": {"horas": 2, "nivel": "nuevo", "modo": "aparte", "descripcion": "Diseño de tapa personalizada",
                 "unidades_amortizacion": 100},   // solo para modo "amortizado"
      "en_sitio": {"horas": 2, "salidas": 1, "descripcion": "Colocación en vidriera"},
      "tercerizados": [                   // trabajos que hace un proveedor; cantidades del PEDIDO completo
        {"servicio": "corte_vinilo_taller_x", "cantidad": 2.5, "margen_pct": 50, "coordinacion_min": 30,
         "linea": "aparte", "descripcion_cliente": "Corte de vinilo"},
        {"descripcion": "Troquelado", "proveedor": "Troqueles Y", "costo_total": 18000, "margen_pct": 40, "linea": "incluido"}
      ],
      "extras": [{"descripcion": "Envío", "monto": 6000}],
      "aplicar_tramo": false
    }
  ],
  "condiciones": {
    "validez_dias": 7,
    "pago": "50% de seña al confirmar y 50% contra entrega",
    "facturacion": "Precio final, con Factura C",
    "entrega": "10 días hábiles desde la aprobación del diseño",
    "notas": ["Incluye una ronda de correcciones del diseño."]
  }
}
```

(Los `//` son aclaraciones de este documento. En el archivo real no van, porque JSON no admite comentarios.)

## Campos

| Campo | Qué es |
|---|---|
| `materiales[].insumo` | id de `insumos.json`. La merma sale del insumo (`merma_pct`) o del parámetro `merma_pct`, salvo que el material traiga la suya. |
| `materiales[].descripcion` + `costo_unitario` | Material que no está cargado. Conviene ofrecer guardarlo como insumo. |
| `impresiones[]` | `perfil` (id de `perfiles_impresion.json`), `caras` impresas por unidad, `formato` (A3, A4, A5, A6, CARTA, OFICIO) o `factor_area` (área relativa a una A4), `fraccion` (cobertura real ÷ cobertura del perfil, por defecto 1) y `desperdicio_pct` (limpiezas, pruebas). |
| `procesos[].proceso` | id de `procesos.json`. Se puede pisar `min_persona`, `min_maquina` o `maquina` para este caso. |
| `procesos[]` sin id | `nombre`, `min_persona`, `min_maquina`, `maquina` (id de `maquinas.json`). |
| `diseno.nivel` | Clave de `parametros.niveles_diseno` (`adaptacion`, `nuevo`, `complejo`). |
| `diseno.modo` | `aparte` (línea propia en el presupuesto), `incluido` (sumado al precio del producto) o `amortizado` (se carga la parte proporcional a `cantidad / unidades_amortizacion`; el resto queda anotado como "por recuperar"). |
| `en_sitio` | `horas` en el lugar (hora de ejecución + `recargo_sitio_pct`) y `salidas` (× `cargo_salida`, sin margen). Generan líneas aparte: colocación y traslado. |
| `tercerizados[]` | Trabajo que hace un proveedor. Va **por pedido**, no por unidad. O bien `servicio` (id de `tercerizados.json`, con `cantidad` en la unidad del servicio; el costo es el mayor entre `precio × cantidad` y el `minimo` del proveedor), o bien `descripcion` + `costo_total` + `proveedor` para un presupuesto puntual. `margen_pct` (sobre la venta; por defecto el parámetro `margen_tercerizado`, pero se pregunta siempre). `coordinacion_min`: tiempo de Rocio coordinando (se cobra con la hora de ejecución y lleva gastos fijos). `linea`: `aparte` (línea propia en el presupuesto, por defecto) o `incluido` (se suma al precio unitario del producto). `descripcion_cliente`: el nombre que ve el cliente. |
| `aplicar_tramo` | Usa el margen por tramo de cantidad en lugar del normal. |

## Unidades de los insumos

El costo unitario es `precio ÷ cantidad` en la `unidad` del insumo: hoja, ml, m, unidad. Ejemplos:

- Vinilo de 60 cm, $13.000 el metro: `precio=13000 cantidad=1 unidad=m ancho_cm=60`.
- Para una superficie, calcular los metros lineales de rollo según el ancho útil y el acomodo, y sumar un margen para el corte.
