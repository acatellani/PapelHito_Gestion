# Pedidos de cambio al skill

Rocio va a pedir cosas que el skill no hace. Algunas valen la pena y requieren **modificar el skill**, y eso no lo puede hacer ella ni Claude en su compu: lo hace quien desarrolla el skill. Este protocolo es para detectarlas, avisarle con claridad y dejarle listo un **prompt** para pasarle al desarrollador.

## Cómo distinguir el caso

| Es un dato | Es un cambio del skill |
|---|---|
| Un precio, un tiempo, un gasto, una máquina, un margen, un proveedor, una receta | Un cálculo que el motor no hace (por ejemplo, IVA discriminado, cuotas, descuentos por cliente, superficie en m² a metros de rollo) |
| Se resuelve con `guardar`, `mercado-guardar` o la puesta en marcha | Un documento nuevo (remito, orden de trabajo, contrato) o un formato distinto del PDF |
| Una condición puntual de un presupuesto (`notas`, `extras`) | Un canal de venta nuevo (Mercado Libre, consignación, temporada) |
| | Un informe nuevo (ventas por mes, rentabilidad por producto) o una integración (Sheets, Drive, WhatsApp) |
| | Un comportamiento de la conversación que se repite y no está en las instrucciones |

**Antes de decir "no se puede", probar:** revisar si se resuelve con lo que hay (`extras`, `notas`, materiales cargados a mano, un proceso nuevo, un parámetro). Si hay una solución provisoria que funciona, ofrecerla y seguir con el presupuesto. Si la solución provisoria es torpe o hay que repetirla cada vez, eso también es un buen motivo para pedir el cambio.

**No pedir cambios por cosas de una sola vez.** Vale la pena cuando Rocio lo va a necesitar de nuevo, cuando lo resuelto a mano le quita tiempo o le genera errores, o cuando afecta el precio que cobra.

## Qué decirle (siempre con estas ideas)

1. **Decir claro que está fuera de lo que hoy hace el skill.** Sin vueltas técnicas. Ejemplo: *"Esto el skill no lo hace hoy. Para agregarlo hay que modificar el skill, y eso lo hace quien lo desarrolla."*
2. **Aclarar que su presupuesto no se frena.** Si hay una solución provisoria, usarla y decir cuál es.
3. **Ofrecer el pedido de cambio** con las opciones de siempre, una pregunta por vez y la recomendada primero:
   - Generar un pedido de cambio para pasarle al desarrollador (Recomendado)
   - Resolverlo por ahora con la solución provisoria, sin pedir el cambio
   - No hace falta, lo dejamos

   Si dice que sí, avanzar. No insistir si dice que no.

## El pedido de cambio

Preguntar solo lo que falte para que el pedido se entienda (de a una pregunta): qué quiere lograr, cómo lo haría hoy a mano y con qué frecuencia le pasa. Después armar el documento.

**Dónde guardarlo:** en `<carpeta de datos>/pedidos_de_cambio/AAAA-MM-DD_<tema-corto>.md` (crear la carpeta si no existe, con la herramienta de escritura). Después **mostrar el contenido completo en el chat**, para que lo copie, y decirle dónde quedó el archivo.

**Versión del plugin:** leerla en `<carpeta de este skill>/../../.claude-plugin/plugin.json`, campo `version`.

**Privacidad:** no incluir nombres de clientes, teléfonos ni datos personales. Sí se pueden incluir sus precios y márgenes, si hacen falta para entender el caso, pero avisarle a Rocio antes de mandarlo.

### Plantilla (completar todo, en español)

```markdown
# Pedido de cambio: <título corto>

> Para pegar en una sesión de Claude Code abierta en el repo `acatellani/PapelHito_Gestion`
> (plugin `papelhito-presupuestos`, versión <X.Y.Z>). Fecha: <AAAA-MM-DD>.

## Qué pidió Rocio
<Sus palabras, lo más textual posible, y el contexto en el que lo pidió: qué presupuesto estaba haciendo.>

## Por qué hoy no se puede
<Qué limitación concreta tiene el skill. Si se sabe: qué archivo o función del motor está involucrado
(`scripts/papelhito.py`, plantillas en `plantillas/`, instrucciones en `SKILL.md` o `referencias/`).>

## Cómo lo resuelve hoy a mano (si lo hace)
<Solución provisoria que se usó y qué tiene de mala: pasos extra, errores posibles, no queda guardado.>

## Qué debería pasar
<Comportamiento deseado, concreto. Incluir un ejemplo con números o una mini conversación entre Rocio y Claude.
Aclarar qué debería ver el cliente (PDF cliente) y qué solo Rocio (PDF interno).>

## Datos nuevos que haría falta guardar
<Campos o archivos nuevos en la carpeta de datos, con valores sugeridos. Cualquier dato nuevo debe poder agregarse
a una instalación ya existente sin pisar lo que Rocio cargó (ver `completar_datos` en el motor).>

## Importancia
<Frecuencia con que se va a necesitar y qué pasa si no se resuelve: pierde tiempo, riesgo de cobrar de menos, etc.>

## Criterios de aceptación
- Tests nuevos en `tests/test_motor.py` y `python -m unittest discover tests` en verde.
- Los números del ejercicio de las 50 agendas no cambian.
- Se actualizan `SKILL.md`, las referencias que correspondan, `README.md` y `GUIA_CONVERSACION.md`.
- Se sube la versión en `.claude-plugin/plugin.json`.

## Restricciones del proyecto
- Solo librería estándar de Python (en la compu de Rocio no se instalan paquetes).
- Las preguntas al usuario van de a una, con al menos 3 opciones y la recomendada primero.
- Español rioplatense, corto y práctico.
- Nunca pisar los datos de la carpeta de Rocio al actualizar el plugin.

## Preguntas abiertas para quien desarrolla
<Decisiones que Rocio no puede tomar y conviene resolver antes de construir.>
```

## Al terminar

- Decirle a Rocio en una o dos líneas qué hacer con el archivo: pasárselo a quien desarrolla el skill. Cuando haya una versión nueva, se actualiza con `/plugin marketplace update papelhito`.
- Si hay una solución provisoria, seguir con el presupuesto.
- Si ya hay un pedido parecido en `pedidos_de_cambio/` (listar la carpeta), decirlo y ofrecer actualizarlo en lugar de crear otro.
