# Puesta en marcha guiada

Se hace la primera vez (cuando `check` dice que no hay carpeta de datos) o cuando Rocio pide "revisar la configuración". Va **de a una pregunta**, con la recomendada primera y "Otra" siempre disponible. Los valores sugeridos salen de los datos iniciales, que vienen del cotizador v6 y del ejercicio de las agendas.

Antes de arrancar, explicarle en 2 líneas para qué sirve: dejar cargado cuánto vale su hora, sus gastos y sus máquinas, para que cada presupuesto salga con el costo real. Se puede cortar en cualquier momento y retomar después.

## Orden

1. **Carpeta de datos.** Opciones: `Documentos\Papelhito` (Recomendado) / otra carpeta que ella diga / una carpeta sincronizada con la nube. Correr `init --carpeta "<ruta>"`.
2. **Alquiler.** Hoy trabaja en su casa y hay $400.000 proyectados.
   - Incluirlo ya, para juntar para el local (Recomendado si el plan es mudarse pronto).
   - No incluirlo hasta que se pague.
   - Incluir una parte.

   → `guardar fijos alquiler incluir=true|false monto=...`
3. **Gastos fijos reales.** Recorrer `mostrar fijos`. Para cada uno: confirmar el monto (pasa a `estado=confirmado`), cambiarlo, o dejarlo pendiente. Primero los que hoy paga de verdad: luz, internet, celular, monotributo, contadora.
4. **Horas.** Horas de trabajo al mes (sugerido 160) y % que se vende (sugerido 70%). Explicar que de ahí sale cuánto pesa cada hora en gastos fijos: hoy, $782.500 ÷ 112 h = $6.987 por hora.
5. **Hora de ejecución** (sugerido $4.800). Mostrarle que con 112 h vendidas eso da unos $537.000 por mes de mano de obra, y que en el cotizador hay referencias (salario mínimo, convenio gráfico) para comparar. Ofrecerle buscar **referencias de mercado de tarifas horarias** (ver `investigar_mercado.md`) antes de decidir.
6. **Hora de diseño** (sugerido $10.700; también se puede ofrecer la búsqueda de referencias de mercado) y **niveles de recargo**: adaptación 0% (Recomendado) / nuevo +25% / complejo o urgente +50%.
7. **Trabajo en el lugar.** Recargo de la hora en sitio: +30% (Recomendado) / +20% / +50%. Después el **cargo fijo por salida** en $.
8. **Margen** normal sobre la venta: 25% (Recomendado) / 30% / 20%. **Margen mínimo** para descuentos por cantidad: 12% (Recomendado) / 15% / 10%.
8 bis. **Margen de trabajos tercerizados** (los que hace un proveedor): 50% (Recomendado) / 30% / 15%. Explicarle que con 50% el cliente paga el doble de lo que cobra el proveedor, y que en cada presupuesto se le va a volver a preguntar. → `guardar parametros margen_tercerizado valor=... estado=confirmado`
9. **Merma** por defecto en materiales: 5% (Recomendado) / 0% / 10%. Se puede poner una distinta por insumo (por ejemplo, film o vinilo).
10. **Máquinas.** Empezar por las que más usa. Para cada una hacen falta: precio de recambio hoy, vida útil en meses, horas de uso por mes y mantenimiento por mes.
    - **Siempre buscar primero en Internet** (ver `investigar_mercado.md`, tipo `maquina`) antes de sugerir un costo o un dato de uso. Mostrar fuentes con fecha y guardar solo lo que Rocio confirme. No proponer valores "razonables" sin fuente.
    - Las **horas de uso por mes** las sabe ella: preguntárselas, mostrando como referencia lo que se haya encontrado.
    - Si la búsqueda no da nada confiable, dejar el dato pendiente y seguir con la siguiente máquina.
    - Con las máquinas que no use todavía, no hace falta cargar nada: se completan cuando aparezca un trabajo que las use.
11. Cerrar con `pendientes`: mostrarle lo que quedó sin confirmar, sin agobiar. Se completa de a poco, en cada presupuesto.

Cada respuesta se guarda en el momento con `guardar parametros <clave> valor=... estado=confirmado` (o la colección que corresponda).
