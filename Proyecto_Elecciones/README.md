# Peruvian_Elections

## Extrapolación (Ámbito 1)

Requiere `cf_clearance` (Cloudflare). Exporta la cookie como variable de entorno:

```bash
export ONPE_CF_CLEARANCE="PEGA_AQUI_TU_VALOR"
python3 extrapolacion.py
```

Alternativa: ponlo en `Proyecto_Elecciones/.env` (se carga automáticamente):

```bash
# .env
ONPE_CF_CLEARANCE=PEGA_AQUI_TU_VALOR
```

Prueba rápida (procesa pocos distritos):

```bash
export ONPE_LIMIT_DISTRICTS=50
python3 extrapolacion.py
```

Para barra de progreso, instala `tqdm`:

```bash
python3 -m pip install tqdm
```
