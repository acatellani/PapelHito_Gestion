# Cómo conversar con el skill de presupuestos

Guía rápida para Rocio. Son conversaciones de ejemplo: lo que Claude pregunta puede variar un poco, pero el recorrido es siempre el mismo.

**Cómo se arranca:** abrir Claude Code y escribir lo que quiere hacer, con sus palabras. No hay comandos que aprender. Si no se activa solo, escribir `/` y buscar "presupuestos".

**Cómo se responde:** Claude pregunta **de a una cosa** y ofrece opciones, la recomendada primero. Se elige una, o se escribe otra con "Otra". Si no sabés un dato, decilo: Claude propone una estimación, la marca como pendiente y seguís.

Los números de estos ejemplos son los del ejercicio de las 50 agendas, y los de la vidriera son de prueba.

---

## 1. Primera vez: la puesta en marcha

> **Rocio:** Quiero hacer la puesta en marcha de presupuestos.

> **Claude:** Dale. Vamos a dejar cargado cuánto vale tu hora, tus gastos y tus máquinas, así cada presupuesto sale con el costo real. Son unas 10 preguntas y podés cortar cuando quieras: lo que cargues queda guardado.
> Primero, ¿dónde guardo tus datos?
> 1. `Documentos\Papelhito` (Recomendado)
> 2. Otra carpeta
> 3. Una carpeta sincronizada con la nube

> **Rocio:** 1

> **Claude:** Listo, creé la carpeta con los valores iniciales. Siguiente: hoy trabajás desde tu casa, pero había $400.000 de alquiler proyectado. ¿Lo cuento en los precios?
> 1. Sí, para ir juntando para el local (Recomendado)
> 2. No, hasta que se pague
> 3. Una parte

> **Rocio:** 2

> **Claude:** Anotado: sin alquiler por ahora. Con eso, cada hora de taller carga unos $3.400 de gastos fijos en vez de $7.000. Cuando empieces a pagar alquiler, decime "contá el alquiler" y se actualiza. Ahora sigamos con tu hora de trabajo: tengo $4.800. ¿Es la correcta o la cambiamos?

*Y así con gastos fijos, horas, diseño, margen, merma y máquinas. Al final Claude muestra lo que quedó pendiente, sin apuro: se completa de a poco, mientras cotizás.*

**Cuándo repetirla:** cuando quieras revisar tarifas o gastos. Decí "quiero revisar la configuración".

---

## 2. Cotizar un pedido (el caso de las 50 agendas)

> **Rocio:** Tengo un pedido de 50 agendas A5 tapa dura para una empresa.

> **Claude:** Tengo guardada la receta "agenda A5 tapa dura". ¿Partimos de esa?
> 1. Sí, y te pregunto solo lo que cambia (Recomendado)
> 2. Armarla de cero
> 3. Otra agenda parecida

> **Rocio:** 1

> **Claude:** Repasemos los componentes. ¿Lleva hoja interior de tapa?
> 1. Sí, Ar-Jet NatuCraft sin imprimir (Recomendado, como la última)
> 2. Sí, pero impresa
> 3. No lleva

> **Rocio:** 1

> **Claude:** ¿Y sobre interno?
> 1. Sí, kraft 270 g sin imprimir (Recomendado, como la última)
> 2. Sí, en papel fotográfico impreso
> 3. No lleva

> **Rocio:** Sí, kraft como siempre.

> **Claude:** Perfecto. Ahora los precios. El papel A5 lo tengo a $11.700 la resma de 1.000 hojas, cargado el 28/11. ¿Sigue igual?
> 1. Sí, sigue igual (Recomendado)
> 2. Cambió

> **Rocio:** Sigue igual.

> **Claude:** ¿Y el cartón de 2 mm? Lo tengo a $23.100 las 50 hojas.

*Así recorre cada material. Después viene el tiempo (cuánto es tuyo y cuánto de máquina), el diseño, y al final el resumen:*

> **Claude:**
> - Costo por agenda: **$9.497,92** (materiales $3.604,62, mano de obra $2.400, gastos fijos $3.493,30).
> - Precio con 25% de margen: **$12.670** por agenda, **$633.500** las 50.
> - Ganancia: $158.604.
> - Quedaron pendientes: 6 gastos fijos sin cargar y la merma de materiales.
>
> ¿Te cierra el precio o ajustamos algo?

> **Rocio:** Son 50, ¿no hay un descuento por cantidad?

> **Claude:** Sí, desde 50 unidades el margen baja del 25% al 15,25%. Con eso queda en $11.210 por agenda, $560.500 las 50. ¿Aplicamos el descuento?
> 1. Sí (Recomendado, es lo que tenías pensado para mayoristas)
> 2. No, dejo el 25%
> 3. Otro margen

### Y si el pedido cambia algo

Si el sobre fuera de papel fotográfico con una imagen A5 a color, Claude lo resuelve así:

> **Claude:** Hay que sumar el costo de imprimir una hoja A5 a color en papel fotográfico. ¿Con qué impresora?
> 1. Epson L3210 (Recomendado, la de las tapas)
> 2. Epson F170
> 3. Otra
>
> ¿Cuánta tinta lleva la imagen?
> 1. Plena: toda la hoja con imagen (Recomendado)
> 2. Semiplena: la mitad
> 3. Casi nada, es un detalle chico

> **Claude:** Ya tengo un perfil guardado para eso: 2 ml por hoja A4, estimado. Una A5 es la mitad, o sea 1 ml. La próxima vez que uses una hoja así, lo propongo solo. Si algún día hacés una prueba real de consumo, decime y lo paso de "estimado" a "medido".

El costo, el precio y la ganancia se recalculan con esa hoja de más.

---

## 3. Cerrar y entregar

Cuando el precio está conforme, Claude pregunta, **una por una**:

> **Claude:** ¿Cuánto vale el presupuesto?
> 1. 7 días (Recomendado)
> 2. 15 días
> 3. 30 días
> 4. Otra

> **Claude:** ¿Condición de pago?
> 1. 50% de seña y 50% contra entrega (Recomendado)
> 2. 100% por adelantado
> 3. Seña variable según monto
> 4. Sin condición impresa
> 5. Otra

> **Claude:** ¿Facturación?
> 1. Precio final, con Factura C (Recomendado)
> 2. Precio final, sin factura
> 3. Otra

Después genera tres cosas y las deja en `Documentos\Papelhito\presupuestos\P-2026-001\`:

- `P-2026-001_cliente.pdf`: el que se manda al cliente. Muestra solo ítems y precios.
- `P-2026-001_interno.pdf`: el desglose para vos (materiales, mano de obra, gastos fijos, ganancia). **No se manda.**
- `whatsapp.txt`: el mensaje listo para copiar y pegar.

> **Claude:** ¿Querés guardar esto como receta, por si te piden otra igual?

---

## 4. Actualizar precios, tiempos y gastos

No hace falta abrir ningún archivo. Se le dice a Claude:

| Qué querés | Qué escribir |
|---|---|
| Cambiar un precio | "El papel fotográfico ahora sale $21.000 el paquete de 100" |
| Cargar un gasto | "La luz este mes fue $38.000" |
| Cargar una máquina | "La laminadora la repondría a $400.000, dura unos 4 años y la uso 10 horas por mes" |
| Un tiempo nuevo | "Anillar una agenda me lleva 2 minutos" |
| Incluir el alquiler | "Contá el alquiler en los precios" |
| Ver lo pendiente | "¿Qué datos me faltan cargar?" |

Claude siempre confirma qué cambió y cuánto valía antes.

---

## 5. Ver y seguir los presupuestos

| Qué querés | Qué escribir |
|---|---|
| Ver la lista | "Mostrame los presupuestos" |
| Marcar uno | "El P-2026-001 lo mandé" · "El P-2026-001 lo aceptaron" · "El P-2026-003 lo rechazaron" |
| Repetir uno vencido | "Recotizá el P-2026-001 con los precios de hoy" |
| Ver una receta | "¿Qué recetas tengo guardadas?" |

---

## 6. Un trabajo en el lugar del cliente (vidriera con vinilo)

> **Rocio:** Me piden el rotulado de una vidriera con vinilo de corte.

> **Claude:** ¿Cuánto vinilo lleva, más o menos?
> *(Se puede decir "2,5 metros lineales" o las medidas de la vidriera, y Claude calcula.)*

> **Rocio:** Dos paños de 1,2 por 1,5. Texto y un logo.

> **Claude:** ¿Y el diseño?
> 1. Hay que diseñarlo desde cero, 2 propuestas (Recomendado)
> 2. El cliente trae el archivo
> 3. Adaptar un diseño que ya existe

> **Claude:** ¿Cuánto tiempo te lleva el corte y el depilado?
> *(Separa tu tiempo del tiempo del plotter. El tuyo cobra mano de obra, el de la máquina va al fondo de mantenimiento.)*

> **Claude:** ¿Cuántas horas calculás en el lugar y cuántas salidas?

El presupuesto sale con **líneas separadas**: rotulado, diseño, colocación y traslado. El cargo por salida va tal cual, sin margen.

---

## 7. Cuando no sabés cuánto cuesta algo: referencias de mercado

Si te falta un precio, un tiempo o una tarifa, el skill puede **buscar en Internet (Argentina)** y proponerte una referencia. Los números de este ejemplo son inventados para mostrar el formato.

> **Claude:** No tengo el precio del vinilo esmerilado. ¿Busco una referencia en Internet?
> 1. Sí, busco (Recomendado)
> 2. Lo cargo yo
> 3. Dejarlo pendiente

> **Rocio:** 1

> **Claude:** Encontré esto (consultado hoy, 30/11/2026):
>
> **Sugerido: $11.000 por metro lineal** (mediana de 3 precios). Rango hallado: $9.000 a $14.000.
>
> Fuentes:
> - Tienda A, 20/11/2026: $11.000 el metro.
> - Tienda B, 18/11/2026: $9.000 el metro.
> - Tienda C, 25/11/2026: $14.000 el metro.
>
> Justificación: son precios de lista, sin descuento por volumen. Dejé afuera una oferta de liquidación.
>
> ¿Qué hacemos?
> 1. Usar $11.000 (Recomendado)
> 2. Usar otro valor
> 3. Dejarlo pendiente por ahora
> 4. Buscar de nuevo con otros criterios

> **Rocio:** Usá $10.500, mi proveedor me lo dejaba así.

Claude guarda **tu valor**, no el sugerido. Queda marcado como *"referencia de mercado del 30/11/2026"* y aparece así en el PDF interno hasta que lo confirmes con tu proveedor real. Ahí le decís "confirmado" y listo.

**Qué podés pedir:**
- "¿Cuánto se cobra por colocar un vinilo en una vidriera?" (precio de venta de mercado)
- "¿Cuánto tarda depilar un logo mediano?" (tiempo típico)
- "¿Cuánto cobra por hora un diseñador gráfico?" (tarifa: te muestra junior, semi-senior y senior, y el equivalente por mes)
- Después de un presupuesto: "¿estoy en línea con el mercado?" Te dice si tu precio cae por debajo, dentro o por encima del rango, sin decirte qué hacer.

**Cosas para tener presentes:**
- Es una **referencia con fecha**, no "el precio correcto". Con la inflación, pasados 30 días Claude te avisa que conviene volver a buscar.
- Con menos de 3 fuentes te lo dice y te deja decidir.
- Nada se guarda sin que vos elijas.

---

## 8. Cuando un proveedor hace parte del trabajo (corte de vinilo)

Mientras no tengas el plotter, el corte lo hace un taller. El skill lo trata como un **trabajo tercerizado**.

> **Claude:** ¿Alguna parte la hace un proveedor?
> 1. Sí, el corte de vinilo (Recomendado, es lo que vienen haciendo)
> 2. Sí, otra cosa
> 3. No, todo lo hago yo

> **Rocio:** 1

> **Claude:** ¿Quién lo hace y cuánto cobra? No tengo cargado ese servicio.
> *(Ella dice, por ejemplo: "Taller X, $7.000 el metro, mínimo $12.000". Claude lo guarda para la próxima vez.)*

> **Claude:** ¿Qué margen le ponemos a este trabajo?
> 1. 50% (Recomendado): el cliente paga el doble de lo que cobra el taller
> 2. 30%
> 3. 15%
> 4. Otro

> **Rocio:** 1

> **Claude:** ¿Cuánto tiempo te lleva coordinarlo (pasar el archivo, ir a buscarlo, revisarlo)?

> **Claude:** ¿Cómo lo ve el cliente?
> 1. Línea aparte: "Corte de vinilo" (Recomendado)
> 2. Incluido en el precio del trabajo

Con 2,5 metros a $7.000 y 30 minutos de coordinación, el taller cobra $17.500 y al cliente le va una línea "Corte de vinilo" por **$46.790**. En el PDF interno ves el proveedor, lo que cobra, el margen y cuánto del precio se va afuera. Cuando compres el plotter, el mismo trabajo pasa a ser propio y el presupuesto se recalcula.

---

## 9. Cuando le pedís algo que el skill no hace

Si pedís algo que el skill no sabe hacer, Claude te lo dice claro y te ofrece dejar listo un pedido para quien lo desarrolla. No se frena tu presupuesto.

> **Rocio:** Este cliente me pide que el presupuesto salga con el IVA discriminado.

> **Claude:** Eso el skill no lo hace hoy. Para agregarlo hay que modificar el skill, y eso lo hace quien lo desarrolla. Mientras tanto, puedo dejarte el precio final y aclarar el IVA en las notas del presupuesto. ¿Querés que prepare un pedido de cambio?
> 1. Sí, generar el pedido de cambio (Recomendado)
> 2. Resolverlo por ahora con la nota, sin pedir el cambio
> 3. No hace falta, lo dejamos

> **Rocio:** 1

> **Claude:** Listo. Lo guardé en `Documentos\Papelhito\pedidos_de_cambio\2026-11-30_iva-discriminado.md` y te lo dejo acá para copiar. Pasáselo a quien desarrolla el skill. Cuando haya una versión nueva, se actualiza con `/plugin marketplace update papelhito`.

El documento ya viene armado para pegarlo en una sesión de Claude Code: qué pediste, por qué hoy no se puede, qué debería pasar, qué datos nuevos hacen falta y cómo comprobar que quedó bien.

**Cuándo lo ofrece:** cuando es algo que vas a necesitar de nuevo (un cálculo, un documento, un canal de venta, un informe), no por cosas de una sola vez ni por cambios de precios o datos, que se resuelven hablándole.

---

## Reglas de oro

1. **Si no sabés un dato, decilo.** Se carga como estimado o pendiente y se completa después.
2. **Los PDFs "interno" no se mandan.** Tienen tus costos y tu ganancia.
3. **Mirá siempre la lista de pendientes** en el resumen: cada dato sin confirmar hace que el costo real sea más alto que el calculado. Los de mercado hay que verificarlos con tu proveedor.
4. **Antes de mandar**, revisá el precio total. Si algo te parece raro, decile a Claude: "esto me parece muy alto/bajo, revisemos".
5. **Los datos son tuyos.** Están en `Documentos\Papelhito`. Para el backup alcanza con copiar esa carpeta.
