# Implementación técnica: Modelo de Extrapolación (Ámbito 1)

Este documento describe lo que se implementó en `Proyecto_Elecciones/extrapolacion.py` a partir de `modelo_extrapolacion_electoral_peru.md`.

## Objetivo

Proyectar el resultado final (100% actas contabilizadas) para **Presidencia** usando:

- Tendencia actual por **distrito** (proporción de votos por candidato en el distrito).
- Progreso del distrito medido por **AC = actasContabilizadas (%)**.
- Agregación **bottom-up** sumando desde distritos → “nacional” (ámbito 1).

## Fuentes de datos (ONPE)

Para cada distrito (nivel 03) se consultan 2 endpoints:

- **Totales del distrito** (para AC y CVV):
  - `resumen-general/totales?...tipoFiltro=ubigeo_nivel_03...`
  - Campos usados:
    - `actasContabilizadas` → **AC**
    - `totalVotosValidos` → **CVV**

- **Participantes del distrito** (votos por candidato):
  - `resumen-general/participantes?...tipoFiltro=ubigeo_nivel_03...`
  - Campos usados:
    - `nombreCandidato`
    - `totalVotosValidos` → **CVVC** (por candidato)

Los ubigeos se recorren con:

- `ubigeos/departamentos`
- `ubigeos/provincias`
- `ubigeos/distritos`

En esta primera versión se usa **solo** `idAmbitoGeografico=1`.

## Fórmulas implementadas (por distrito)

Tomando los nombres del documento:

- \(CVVD = \frac{CVV \cdot 100}{AC}\)
- \(CVVR = CVVD - CVV\)
- \(PVVC = \frac{CVVC}{CVV}\) (se calcula con votos, no se confía en el campo `porcentajeVotosValidos`)
- \(CVVRC = CVVR \cdot PVVC\)

En código:

- `cvv = totales["totalVotosValidos"]`
- `ac = totales["actasContabilizadas"]`
- `cvvd = (cvv * 100.0) / ac`
- `cvvr = max(0.0, cvvd - cvv)`
- Por candidato: `remaining[cand] = cvvr * (votes_cand / cvv)`

## Reglas por defecto / manejo de bordes

- **Si `AC <= 0` o `CVV <= 0`**:
  - Se “omite” la extrapolación (predicción restante = 0 para ese distrito).
  - Igual se agregan los **votos actuales** por candidato (si existen).
  - Se contabiliza en `_meta` como “skipped”.

Estas decisiones siguen los defaults acordados para empezar.

## Agregación (bottom-up)

La agregación real se hace sumando contribuciones por distrito:

- `current_total[candidato] += votos_actuales_distrito`
- `remaining_total[candidato] += votos_restantes_estimados_distrito`

Esto equivale a sumar distrito→provincia→región→ámbito, solo que se puede computar directamente a nivel “nacional” mientras iteramos (la suma es asociativa).

Si luego quieres salidas intermedias (por provincia/región), se agregan “buckets” con claves:

- provincia: `(departamento, provincia)`
- región: `departamento`

## Salida

El script calcula por candidato:

- `current_votes`
- `pred_remaining_votes`
- `projected_votes = current + remaining`
- `projected_pct` (porcentaje final estimado)

Y además imprime una tabla “bonita” con:

- Top 4 candidatos por `projected_votes`
- Una fila `OTHERS` con el resto

Los porcentajes se imprimen con **3 decimales**.

## Autenticación / Cloudflare (`cf_clearance`)

La ONPE está protegida por Cloudflare; por eso el script requiere la cookie **`cf_clearance`**.

Se pasa por variable de entorno:

- `ONPE_CF_CLEARANCE` = valor de `cf_clearance` (solo el valor, no todo el header `Cookie:`)
  - Puede definirse en `Proyecto_Elecciones/.env` y el script lo carga automáticamente.

## Cómo ejecutar

Desde `Proyecto_Elecciones/`:

```bash
export ONPE_CF_CLEARANCE="PEGA_AQUI_TU_VALOR"
python3 extrapolacion.py
```

Opcionales:

- Limitar distritos (para pruebas rápidas):

```bash
export ONPE_LIMIT_DISTRICTS=50
python3 extrapolacion.py
```

- Dormir entre requests:

```bash
export ONPE_SLEEP_S=0.1
python3 extrapolacion.py
```

## Qué falta (futuro)

- Incluir **ámbito 2** (Extranjero) y sumar ambos.
- Persistir cache local de respuestas para no golpear tanto la API.
- Salidas por región/provincia/distrito (y export CSV).

