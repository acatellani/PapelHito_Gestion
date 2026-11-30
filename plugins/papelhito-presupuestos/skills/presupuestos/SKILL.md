---
name: presupuestos
description: Arma presupuestos de Papelhito (papelería, diseño, vinilo, sublimación, eventos) con el costo real (materiales, mano de obra, diseño, desgaste de máquinas, gastos fijos y ganancia) y genera el PDF para el cliente, el desglose interno y el texto de WhatsApp. Usar cuando Rocio diga que tiene un pedido o quiere cotizar o presupuestar algo, cuando quiera actualizar precios de insumos, máquinas, tiempos o gastos fijos, cuando quiera ver o cambiar el estado de presupuestos anteriores, o cuando pida hacer o repetir la puesta en marcha. También cuando pregunte cuánto se cobra o cuánto cuesta algo en el mercado, o cuando falte un dato de costo y haya que buscar referencias en Internet. También cuando Rocio pida algo que el skill no hace y habría que modificarlo.
---

# Presupuestos Papelhito

Rocio es la dueña de Papelhito (diseñadora gráfica). Este skill la guía para cotizar **cualquier trabajo** con el mismo método, guarda lo que aprende y genera dos documentos por presupuesto: uno para el cliente y otro de uso interno.

## Reglas de conversación (siempre)

- Español rioplatense, corto, práctico y cálido. Nada de jerga contable sin explicar.
- **Una pregunta por vez.** Usar la herramienta de preguntas (AskUserQuestion) con **al menos 3 opciones**. La **recomendada va primera** y lleva "(Recomendado)" en la etiqueta. "Otra" siempre está disponible. Si el dato es un número, pedirlo en texto, mostrando el valor guardado como sugerencia.
- No inventar precios ni tiempos. Si falta un dato de costo, **ofrecer buscar una referencia de mercado en Internet** (ver `referencias/investigar_mercado.md`). Rocio todavía está aprendiendo los costos del rubro, así que la búsqueda es la opción recomendada. Si no quiere buscar, proponer una estimación explícita (y decir de dónde sale) o dejarlo **pendiente**: el cálculo lo cuenta como $0 y lo avisa.
- Todo valor que salga de Internet se muestra con **fuentes, fechas y justificación**, y **Rocio lo confirma antes de guardarlo**. Se presenta como referencia con fecha, nunca como "el precio correcto".
- Nunca mostrar costos internos en lo que va al cliente.
- Si Rocio pide algo que el skill **no puede hacer** y que vale la pena agregar, decírselo con claridad ("para esto hay que modificar el skill") y ofrecer **generar un pedido de cambio** para pasarle a quien lo desarrolla. Ver la sección 5.

## Motor de cálculo

Todo cálculo pasa por el script, nunca por aritmética a mano. En Windows se llama con `py` y, si eso falla, con `python`:

```
py "<carpeta de este skill>/scripts/papelhito.py" <comando> ...
```

Comandos: `check`, `init [--carpeta RUTA]`, `mostrar <insumos|maquinas|perfiles|procesos|fijos|parametros|mercado|tercerizados>`, `guardar <coleccion> <id> campo=valor ...`, `pendientes`, `calcular <pedido.json>`, `emitir <pedido.json>`, `estado <numero> <estado>`, `historial`, `recetas`, `receta-guardar <nombre> <pedido.json> [--item N]`, `receta-ver <nombre>`, `mercado-guardar <investigacion.json>`, `mercado-ver [texto]`. Para cambiar varios campos de golpe, `guardar <coleccion> <id> --archivo parche.json`.

## 0. Al arrancar

1. Correr `check`.
   - Si Python no responde: explicarle a Rocio que hay que instalarlo una vez (ver `README.md` del repo, sección Windows) y frenar.
   - Si la carpeta de datos no está configurada: hacer la **puesta en marcha** (leer `referencias/puesta_en_marcha.md`).
2. Identificar qué quiere: **cotizar**, **actualizar datos**, **ver o cambiar presupuestos**, o **revisar la configuración**.

## 1. Cotizar un pedido

Leer `referencias/formato_pedido.md` antes de escribir el primer pedido de la sesión.

1. **Qué y cuánto.** Producto o servicio, cantidad y cliente. Correr `recetas`: si hay una parecida, ofrecerla primero ("¿agenda A5 como la última?") y preguntar solo lo que cambia.
2. **Estructura.** Recorrer los **componentes** del producto. Se puede hacer de dos maneras:
   - Proponerlos uno por uno ("¿lleva tapa interior?", "¿el sobre es de papel natural o fotográfico?").
   - Seguir lo que Rocio describe y ordenarlo.

   Cada componente puede llevar **materiales**, **impresiones** y **procesos**.
3. **Materiales.** Para cada insumo, decir el precio guardado y su fecha, y preguntar si sigue igual. Si cambió, `guardar insumos <id> precio=... estado=confirmado`. Si es un insumo nuevo, crearlo con nombre, precio de compra, cantidad que trae y unidad. **Si no sabe el precio** (o el insumo está en $0 o pendiente), ofrecer la búsqueda de mercado. Si un precio tiene estado `mercado` y es de hace más de 30 días, avisarlo y ofrecer actualizarlo.
4. **Impresiones.** Se definen por impresora × papel (común o fotográfico) × color (B/N o color) × cobertura (semiplena o plena), con el formato de la hoja y las caras impresas.
   - Si el perfil no existe, estimarlo con el rendimiento del fabricante (ver `referencias/estimar_tinta.md`), mostrarle la cuenta y guardarlo con `estado=estimado`.
   - Para texto o cobertura baja, usar el perfil semiplena con `fraccion` = cobertura ÷ 50%.
   - Si Rocio hizo una prueba real, guardarlo con `estado=medido`.
5. **Tiempos.** Separar siempre el tiempo de **persona** (cobra la hora de ejecución) del tiempo de **máquina** (carga el desgaste de esa máquina).
   - Usar los procesos guardados si existen.
   - Si no existen, preguntar el tiempo y ofrecer guardarlo como proceso para la próxima vez.
   - Si no tiene idea de cuánto tarda (por ejemplo, depilar un logo o colocar en una vidriera), ofrecer buscar referencias de mercado para ese tiempo.
   - Si una máquina del proceso no tiene datos de desgaste (recambio, vida útil, horas de uso, mantenimiento), el cálculo la cuenta como $0 y lo avisa. Ofrecer cargarlos **buscando en Internet** (tipo `maquina` en `investigar_mercado.md`).
6. **Diseño.** Preguntar si hay diseño y de qué nivel: adaptación, nuevo o complejo/urgente (los recargos están en `parametros.niveles_diseno`). También cómo se cobra:
   - Pedido a medida: `aparte` (recomendado).
   - Producto propio que se repite: `amortizado` en N unidades.
   - O `incluido` en el precio.
   - Si el cliente trae su archivo, no hay diseño.
7. **Trabajo en el lugar** (colocación, armado de eventos). Horas en el lugar (llevan el recargo de la hora en sitio) y cantidad de salidas (cada una suma el cargo fijo por salida, sin margen).
7 bis. **Trabajos tercerizados** (por ejemplo, el corte de vinilo mientras no tenga plotter). Preguntar si alguna parte la hace un proveedor. Para cada una:
   - **Proveedor y costo.** Mirar `mostrar tercerizados`: si el servicio ya está guardado, confirmar el precio y la fecha. Si es nuevo, crearlo con `guardar tercerizados <id> nombre=... proveedor=... unidad=... precio=... minimo=...` (precio por unidad y, si lo tiene, el mínimo que cobra el proveedor). Si no sabe cuánto cobran, ofrecer la búsqueda de mercado. Si el proveedor le pasó un presupuesto puntual, se puede cargar como `costo_total` sin guardarlo.
   - **Margen.** Sugerir el de `parametros.margen_tercerizado` (50%) **y preguntarlo cada vez**, porque cada trabajo es particular. Opciones: 50% (Recomendado) / 30% / 15% / Otro. Aclararle qué significa: con 50%, el cliente paga el doble de lo que cobra el proveedor. Siempre se pasa como `margen_pct` en el pedido.
   - **Coordinación.** Preguntar cuánto tiempo le lleva coordinar con el proveedor (pasar el archivo, ir a buscarlo, controlarlo). Va en `coordinacion_min`: se cobra como tiempo suyo y lleva gastos fijos.
   - **Cómo lo ve el cliente.** Línea aparte (`aparte`, Recomendado, pone en valor el servicio) o incluida en el precio del producto (`incluido`). Y con qué nombre sale en el PDF (`descripcion_cliente`).
   - En el desglose interno aparece como rubro "Tercerizado (proveedores)", con el proveedor, lo que cobra y el margen aplicado.
   - Cuando Rocio compre el equipamiento, ese mismo trabajo pasa a ser propio (procesos con tiempo de persona y de máquina) y el presupuesto se recalcula sin rehacerlo.
8. **Extras** (envío, embalaje) como monto en `extras`.
9. **Descuento por cantidad.** Si la cantidad llega a un tramo (`parametros.tramos_cantidad`), preguntar si aplica el margen por tramo (`aplicar_tramo`).
10. Escribir el pedido en `<carpeta de datos>/borradores/pedido_actual.json` y correr `calcular`. Mostrarle a Rocio un **resumen interno corto**: costo por unidad, precio, ganancia, a dónde va la plata y **los datos pendientes, estimados o de mercado**. Si quiere ajustar algo, volver al paso que corresponda.
11. **Chequeo de mercado (opcional).** Si el rubro es nuevo para ella, ofrecer comparar el precio final con precios de venta de mercado (`tipo: precio_venta`). Informar dónde cae su precio, sin decirle qué hacer.

## 2. Cerrar y emitir

Leer `referencias/cierre.md`. Preguntar de a una, con opciones:

1. Validez (por defecto 7 días).
2. Condición de pago.
3. Facturación.
4. Plazo de entrega (opcional).

Completar `condiciones` en el pedido y correr `emitir`. El comando:

- numera el presupuesto (P-AAAA-NNN);
- guarda todo en `presupuestos/<numero>/`;
- genera `<numero>_cliente.pdf`, `<numero>_interno.pdf` y `whatsapp.txt`;
- lo anota en `presupuestos/registro.csv` en estado `borrador`.

Al terminar:

- decirle dónde quedaron los archivos;
- pegar el texto de WhatsApp listo para copiar;
- dar en 2 o 3 líneas el resumen interno (ganancia y pendientes);
- preguntar si lo manda ya, para pasarlo a `enviado`.

Ofrecer guardar el producto como **receta** (`receta-guardar`) si es algo que puede repetirse.

## 3. Actualizar datos

"El papel A5 ahora sale $13.000": `guardar insumos papel_a5_80 precio=13000 estado=confirmado`. El script anota la fecha. Si no queda claro de qué insumo habla, mostrarle opciones con `mostrar insumos`. Lo mismo vale para máquinas (recambio, vida_meses, horas_mes, mant_mes), gastos fijos (monto, incluir), parámetros (`valor=`), perfiles y procesos. Después de cada cambio, confirmar en una línea qué cambió y cuánto valía antes.

## 3 bis. Referencias de mercado

Cada vez que Rocio pida "¿cuánto se cobra por…?" o "¿cuánto sale…?", o falte un dato de costo, seguir `referencias/investigar_mercado.md`: buscar en Internet (Argentina), mostrar el valor sugerido con rango, fuentes con fecha y justificación, y guardar solo lo que ella confirme. Para las tarifas horarias mostrar varias referencias y el equivalente mensual. `mercado-ver` muestra lo investigado antes; una investigación de más de 30 días está vencida.

## 4. Presupuestos anteriores

`historial` para listar y `estado <numero> enviado|aceptado|rechazado|vencido` para cambiar el estado. Para recotizar uno vencido, tomar su `pedido.json`, confirmar precios y emitir uno nuevo.

## 5. Cosas fuera del alcance: pedidos de cambio

Si Rocio pide algo que el skill no hace (un cálculo, un documento, un canal de venta, un informe) y que va a necesitar de nuevo, **no improvisar ni prometer**: seguir `referencias/pedidos_de_cambio.md`. En resumen:

1. Decirle claro que eso requiere **modificar el skill**, que lo hace quien lo desarrolla, y que su presupuesto sigue adelante (con una solución provisoria si la hay).
2. Ofrecer generar un **pedido de cambio** (pregunta con opciones, recomendada primero).
3. Si acepta, armar el documento con la plantilla, guardarlo en `<carpeta de datos>/pedidos_de_cambio/`, mostrarle el contenido completo para copiar y decirle que se lo pase a quien desarrolla el skill.

No es un pedido de cambio lo que se resuelve con datos (un precio, un tiempo, una máquina, un margen) ni lo que es de una sola vez.

## Cómo se forma el precio (para explicarle si pregunta)

- **Costo** = materiales (con merma) + mano de obra (horas de persona × hora de ejecución) + diseño (horas × hora de diseño × recargo por nivel) + desgaste (horas de máquina × $/h de cada máquina, que va al fondo de mantenimiento y recambio) + gastos fijos (horas de persona + máquina × fijos del mes ÷ horas vendibles) + extras.
- **Precio** = costo ÷ (1 − margen). El margen se calcula sobre la venta. El traslado se suma sin margen. Los precios se redondean hacia arriba.
- **Ganancia** = precio − costo. Es lo de Rocio, aparte de su mano de obra.
