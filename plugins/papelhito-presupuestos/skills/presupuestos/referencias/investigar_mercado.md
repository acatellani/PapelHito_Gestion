# Investigar referencias de mercado (Argentina)

Rocio todavía está aprendiendo cuánto cuestan las cosas. Cuando falta un dato de costo, el skill **no lo deja en $0 en silencio ni lo inventa**: busca en Internet, muestra lo que encontró con fuentes y fechas, y **Rocio decide**. Nada se guarda sin su confirmación.

Se usa la búsqueda web (WebSearch / WebFetch) de Claude Code. Si esas herramientas no están disponibles, decirlo, ofrecer cargar el dato a mano o dejarlo pendiente, y seguir.

## Cuándo se dispara

| Situación | Tipo | Ejemplo |
|---|---|---|
| Falta el precio de un insumo, o Rocio dice "no sé cuánto sale" | `insumo` | vinilo autoadhesivo, papel ilustración, transfer |
| Falta el tiempo típico de un proceso | `tiempo` | depilado de un logo, colocación de vinilo en vidriera |
| Falta una tarifa horaria o Rocio duda de la que tiene | `tarifa` | hora de diseño gráfico, hora de colocación |
| Faltan datos de una máquina (recambio, vida útil, mantenimiento) | `maquina` | plotter de corte, laminadora, guillotina |
| Presupuesto terminado: ¿está en línea con el mercado? | `precio_venta` | rotulado de vidriera, 50 agendas A5 |

Ofrecerlo con las opciones de siempre (la recomendada primero), por ejemplo: *"No tengo el precio del vinilo esmerilado. ¿Busco una referencia en Internet? 1) Sí (Recomendado) · 2) Lo cargo yo · 3) Dejarlo pendiente"*.

Para el **precio de venta**, ofrecerlo siempre al mostrar el resumen de un presupuesto de un rubro que no conoce bien, como chequeo de cordura. No para productos que ya vendió muchas veces.

## Antes de buscar: ¿ya hay una investigación vigente?

Correr `mercado-ver <palabra>`.

- **Vigente (30 días o menos):** mostrarla y proponerla de nuevo, sin buscar otra vez.
- **Vencida o inexistente:** buscar. Si es vencida, mostrar el valor viejo para comparar.

## Cómo buscar

1. **Consultas cortas y específicas**, en español y con la unidad. Ejemplos: "vinilo autoadhesivo 60 cm precio por metro", "precio colocación vinilo vidriera", "tarifa diseño gráfico hora Argentina".
2. **Solo Argentina y pesos argentinos.** Descartar dólares y otros países. Si una fuente está en dólares, no convertir sin avisar: mostrarla aparte y decir con qué cotización se convertiría.
3. **Fuentes con fecha.** Preferir las de los últimos 60 días. Una fuente sin fecha visible no cuenta como evidencia fuerte: se menciona, pero no entra en el cálculo.
4. **Priorizar** tiendas y distribuidores argentinos (precio de lista a la vista), cámaras, asociaciones y tarifarios publicados, notas de rubro. Con cuidado las ofertas de Mercado Libre (puede ser un vendedor chico o una liquidación) y los foros (opiniones, no precios).
5. **Mínimo 3 fuentes independientes** para sugerir un valor. Con menos, decirlo ("encontré solo 2, es poco para fijar un precio") y dejar que Rocio decida si lo usa.
6. **Normalizar a la unidad del insumo.** Ejemplo: rollo de 1,22 m × 50 m a $X → $/metro lineal del ancho que usa Rocio. Mostrar la cuenta.
7. **Descartar valores extremos** (ofertas de liquidación o precios claramente de otro producto) y decir cuáles y por qué.
8. **Sugerido = mediana** de lo que quedó. Mostrar el rango (mínimo y máximo).
9. **Usar las propias palabras.** Resumir los datos; no copiar textos de las páginas. Cada fuente va con el título, la fecha, el dato puntual hallado y la URL.

## Cómo se muestra (siempre este formato)

```
Referencia de mercado: vinilo autoadhesivo 60 cm, precio por metro lineal
Consultado hoy, 30/11/2026

Sugerido: $11.500 por metro (mediana de 5 precios)
Rango hallado: $9.800 a $14.200

Fuentes:
- <Tienda A>, 22/11/2026: $11.500 el metro. <url>
- <Tienda B>, 18/11/2026: $9.800 el metro. <url>
- ...

Justificación: la tienda X queda afuera porque vende marca premium (+40%).
Los precios son de lista, sin descuento por volumen.
Ojo: la fuente más vieja es de hace 45 días y desde entonces la inflación fue de ~X%.
```

Si alguna fuente tiene más de 30 días, avisar y **no ajustar por inflación sola**: mencionarlo y dejar que Rocio decida.

Cerrar con las opciones (la recomendada primero):

1. Usar el valor sugerido (Recomendado)
2. Usar otro valor (lo escribe ella)
3. Dejarlo pendiente por ahora
4. Buscar de nuevo con otros criterios

## Cómo se guarda (solo después de que Rocio elige)

Escribir un archivo `investigacion.json` en `<carpeta de datos>/borradores/` (con la herramienta de escritura, no por la línea de comandos, para evitar problemas con las comillas en Windows) y correr:

```
py scripts/papelhito.py mercado-guardar "<carpeta de datos>/borradores/investigacion.json"
```

```json
{
  "id": "vinilo_autoadhesivo_60",
  "concepto": "Vinilo autoadhesivo 60 cm, por metro lineal",
  "tipo": "insumo",
  "unidad": "m",
  "rango": {"min": 9800, "max": 14200},
  "sugerido": 11500,
  "criterio": "mediana de 5 precios de lista de tiendas argentinas",
  "justificacion": "Se descartó una oferta de liquidación y una marca premium.",
  "fuentes": [
    {"titulo": "Tienda A", "url": "https://...", "fecha": "2026-11-22", "dato": "$11.500 el metro"}
  ],
  "aplicar": {
    "coleccion": "insumos",
    "id": "vinilo_autoadhesivo_60",
    "campos": {"precio": 11500, "cantidad": 1}
  }
}
```

- `aplicar.campos` lleva **lo que Rocio eligió**, no necesariamente lo sugerido.
- **Sin fuentes con url y fecha, el comando se niega a guardar.**
- El dato queda con `estado: "mercado"`, la fecha y la referencia a la investigación. Aparece en el desglose interno como *"referencia de mercado del 30/11/2026"* hasta que lo confirme con su proveedor real. Entonces se pasa a `confirmado`.
- Para `maquina`, `aplicar` apunta a `maquinas` (campos `recambio`, `vida_meses`, `mant_mes`; las `horas_mes` de uso las dice Rocio). Siempre se busca antes de sugerir un valor.
- Para `tarifa` y `tiempo`, `aplicar` puede apuntar a `parametros` (por ejemplo `hora_diseno`, campo `valor`) o a `procesos` (campo `min_persona`).
- Para `precio_venta` no se aplica nada: se guarda sin `aplicar` y se usa solo para comparar.

## Tarifas horarias: más cuidado

Son lo más difícil de comparar, porque dependen de la experiencia, la zona y si es freelance o estudio. Siempre:

- Mostrar **varias referencias** (junior, semi-senior, senior) en lugar de un solo número, y aclarar cuál se parece más a Rocio.
- Mostrar el equivalente **mensual** con las horas que ella vende (por ejemplo, $10.700/h × 112 h). Es lo que de verdad importa: ¿puede vivir de eso?
- Recordar que una tarifa horaria tiene que cubrir cargas, gastos fijos y vacaciones, no solo "un sueldo".
- Las referencias oficiales (salario mínimo, convenios) son pisos de relación de dependencia. Sirven como comparación, no como tarifa de un servicio independiente. El cotizador v6 ya trae algunas de estas referencias.

## Comparar el precio final con el mercado

Después de un presupuesto, si Rocio acepta ver la referencia de `precio_venta`:

- Mostrar dónde cae su precio: **por debajo**, **dentro** o **por encima** del rango hallado, con los números.
- No decirle que "tiene que" subir o bajar. Presentarlo como información: *"estás un 20% por debajo de la mediana: ¿es una decisión o un descuido?"*.
- Si está por debajo del mercado **y** su ganancia es baja, avisarlo con claridad: probablemente esté regalando trabajo.
- Los precios de venta de mercado no entran al cálculo del costo.

## Límites

- **Nunca** guardar un valor de mercado sin que Rocio lo elija.
- **Nunca** presentar una referencia como "el precio correcto". Es una referencia, con fecha.
- Si no se encuentra nada confiable, decirlo ("no encontré precios claros") y proponer dejarlo pendiente, o que consulte a un proveedor. No inventar.
- En las búsquedas no incluir datos de clientes.
