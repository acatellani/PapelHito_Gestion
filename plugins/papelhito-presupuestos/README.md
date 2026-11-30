# papelhito_ · Presupuestos (plugin de Claude Code)

Skill para que Rocio arme presupuestos con el costo real: materiales, mano de obra, diseño, desgaste de máquinas, gastos fijos y ganancia. Por cada presupuesto genera:

- el **PDF para el cliente**;
- el **PDF de uso interno** con el desglose;
- el **texto para WhatsApp**.

## Instalación en Windows (una sola vez)

1. **Python 3.** Abrir PowerShell y correr `winget install Python.Python.3.12`, o bajarlo de python.org y marcar *Add python.exe to PATH*. Para verificar, correr `py --version`.
2. **Claude Code** instalado y con sesión iniciada.
3. Dentro de Claude Code:
   ```
   /plugin marketplace add acatellani/PapelHito_Gestion
   /plugin install papelhito-presupuestos@papelhito
   ```
4. Decirle a Claude: *"quiero hacer la puesta en marcha de presupuestos"*. Va a preguntar dónde guardar los datos (por defecto `Documentos\Papelhito`) y va a ir cargando, de a una pregunta, gastos, tarifas y máquinas.

Para los PDFs usa Microsoft Edge, que ya viene con Windows. No hace falta instalar nada más.

## Uso

- *"Tengo un pedido de 50 agendas A5 para un café"*
- *"El papel fotográfico ahora sale $21.000 el paquete de 100"*
- *"No sé cuánto sale el vinilo esmerilado, buscá una referencia"*
- *"Pasá el P-2026-003 a aceptado"* · *"¿Qué presupuestos tengo pendientes?"*

## Trabajos tercerizados

Si un proveedor hace parte del trabajo (por ejemplo, el corte de vinilo), se carga como servicio tercerizado: proveedor, precio por unidad y mínimo. En cada presupuesto se sugiere un margen del 50% y se pregunta, y se puede sumar el tiempo de coordinación de Rocio. El cliente lo ve como línea aparte o incluido en el precio, y en el desglose interno aparece como rubro propio.

## Pedidos de cambio

Si Rocio pide algo que el skill no hace y vale la pena agregar, Claude se lo dice y le ofrece generar un pedido de cambio: un documento en `Documentos\Papelhito\pedidos_de_cambio\` listo para pegar en una sesión de Claude Code abierta en este repo. Está pensado para quien desarrolla el skill.

## Referencias de mercado

Cuando falta un precio, un tiempo o una tarifa, el skill busca en Internet (solo Argentina, en pesos), propone un valor con rango, fuentes y fechas, y guarda únicamente lo que Rocio confirme. Esos datos quedan marcados como *referencia de mercado* con su fecha hasta que se verifiquen. Necesita que Claude Code tenga habilitada la búsqueda web.

## Actualizar

```
/plugin marketplace update papelhito
```

Los datos de Rocio (precios, recetas, presupuestos) viven en su carpeta de datos, **fuera del plugin**: actualizar nunca los pisa. La ruta queda anotada en `%USERPROFILE%\.papelhito\config.json`.

## Estructura

```
.claude-plugin/            plugin.json
skills/presupuestos/
  SKILL.md                 flujo y reglas de conversación
  referencias/             formato del pedido, cierre, puesta en marcha, estimar tinta, investigar mercado
  scripts/papelhito.py     motor de cálculo + PDFs (solo librería estándar)
  plantillas/              HTML cliente / interno + logo
  datos_iniciales/         valores semilla (cotizador v6 + ejercicio agendas) y receta de agenda
tests/                     python -m unittest discover tests  (desde esta carpeta)
```

## Carpeta de datos de Rocio

```
insumos.json  maquinas.json  perfiles_impresion.json  procesos.json  gastos_fijos.json  parametros.json  mercado.json  tercerizados.json
recetas/        productos guardados para reusar
borradores/     pedido en curso
presupuestos/   registro.csv + una carpeta por presupuesto (pedido, cálculo, PDFs, WhatsApp)
```

Para el backup alcanza con copiar esa carpeta.
