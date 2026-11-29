# Cierre del presupuesto

Se pregunta **de a una**, después de que Rocio vio el resumen interno y está conforme con el precio. Cada pregunta lleva al menos 3 opciones, con la recomendada primera, y "Otra" siempre está disponible.

## 1. Validez
- **7 días (Recomendado)**: protege contra subas de insumos.
- 15 días: para clientes comerciales que tienen que aprobar internamente.
- 30 días: más cómodo para el cliente, más riesgo con la inflación.

→ `condiciones.validez_dias`

## 2. Condición de pago
- **50% de seña al confirmar y 50% contra entrega (Recomendado)**
- 100% por adelantado
- Seña variable según el monto (preguntar la regla)
- Sin condición impresa (se arregla aparte)

→ `condiciones.pago`, con el texto como va en el PDF (vacío si es "sin condición impresa").

## 3. Facturación
- **Precio final, con Factura C (Recomendado)**
- Precio final, sin factura
- Otra

→ `condiciones.facturacion`. Rocio es monotributista: los precios son finales y no se discrimina IVA.

## 4. Entrega (opcional)
Preguntar el plazo si el trabajo lo amerita. Ejemplos: "10 días hábiles desde la aprobación del diseño", "a coordinar", "el día del evento". → `condiciones.entrega`

## Notas
Lo que Rocio quiera aclarar (rondas de correcciones incluidas, qué no incluye, etc.) va en `condiciones.notas` (lista).
