# Estimar consumo de tinta (perfil nuevo)

Un perfil es: impresora × papel (común o fotográfico) × color (bn o color) × cobertura (semiplena ≈ 50%, plena ≈ 100%). Se guarda como **ml por hoja A4**. Para otros formatos, el script lo escala por área.

## Cuando no hay medición
1. Buscar el rendimiento declarado por el fabricante: ml de la botella y páginas a una cobertura dada (Epson usa ISO, alrededor del 5%).
2. ml por A4 a esa cobertura = ml ÷ páginas.
3. Semiplena = ese valor × (50 ÷ cobertura del fabricante). Plena = semiplena × 2.
4. **Papel fotográfico en calidad alta** consume mucho más que el común: el rendimiento del fabricante no sirve. Partir de la referencia guardada (L3210 foto color plena = 2 ml por A4, estimado) y avisar que hay que medir.
5. Mostrarle la cuenta a Rocio en 2 o 3 líneas y guardar:
   `guardar perfiles <impresora>_<papel>_<color>_<cobertura> impresora=<id> papel=... color=... cobertura=... ml_por_a4=... tinta=<id insumo> estado=estimado nota="..."`

Ejemplo (L3210, negro): 65 ml rinden 4.500 páginas al 5%. Eso da 0,0144 ml por A4 al 5%, 0,144 en semiplena y 0,289 en plena.

## Cobertura baja (texto)
Usar el perfil **semiplena** con `fraccion` = cobertura real ÷ 50. Ejemplo: el interior de la agenda tiene 5,38% de cobertura, entonces `fraccion` = 0,1076. Si hay un PDF, la cobertura se puede medir.

## Medición real (para pasar a "medido")
Proponerle a Rocio esta prueba:

1. Marcar el nivel de la botella o del tanque.
2. Imprimir N hojas iguales (20 o más) del tipo que se quiere medir.
3. Medir cuántos ml bajaron. ml por A4 = ml ÷ N, escalado a A4 si la hoja era de otro tamaño.

Guardar con `estado=medido`.

## Desperdicio
Las limpiezas de cabezal y las pruebas se cargan con `desperdicio_pct` en cada impresión (en el ejercicio de la agenda se usó 50% para el negro).
