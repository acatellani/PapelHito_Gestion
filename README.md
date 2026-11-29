# PapelHito · Gestión

Herramientas de Claude Code para la gestión de **Papelhito** (Soluciones gráficas & Eventos).

| Plugin | Qué hace |
|---|---|
| [`papelhito-presupuestos`](plugins/papelhito-presupuestos/) | Arma presupuestos con el costo real (materiales, mano de obra, diseño, desgaste de máquinas, gastos fijos y ganancia) y genera el PDF para el cliente, el desglose interno y el texto para WhatsApp. |

## Instalar (en Claude Code)

```
/plugin marketplace add acatellani/PapelHito_Gestion
/plugin install papelhito-presupuestos@papelhito
```

Para actualizar: `/plugin marketplace update papelhito`

Requisito en Windows: Python 3 (`winget install Python.Python.3.12`). Ver el README de cada plugin.
