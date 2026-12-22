# Mi plata clara

> En construcción. Asistente de finanzas personales con LLM: lee tus movimientos bancarios,
> clasifica cada gasto, responde preguntas en español sobre tu plata y te propone planes
> para recortar gastos y ahorrar.

## Qué hace

- **Clasifica tus gastos** en categorías (mercado, domicilios, transporte, suscripciones...).
- **Tablero** con gasto por categoría y por mes, pagos recurrentes y gastos hormiga.
- **Chat con tus datos:** "¿cuánto gasté en domicilios este mes?". Las cifras las calcula el código, no el LLM.
- **Asesor de presupuesto:** dónde recortar, tres planes (suave, moderado, ambicioso) y opciones de ahorro comparadas con tasas reales.

## Privacidad

Tus movimientos reales nunca salen de tu computador ni se suben a este repositorio.
La demo pública usa datos inventados.

> Herramienta de educación financiera. No es asesoría de inversión ni recomienda entidades o productos específicos.

## Hoja de ruta

- [ ] Lectura de movimientos del banco
- [ ] Clasificación con reglas
- [ ] Clasificación con LLM
- [ ] Tablero
- [ ] Chat con tus datos
- [ ] Asesor de presupuesto
- [ ] Demo pública

## Cómo correrlo

En Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pytest
```

Para generar los movimientos de ejemplo:

```powershell
python -m ingesta.sintetico
```
