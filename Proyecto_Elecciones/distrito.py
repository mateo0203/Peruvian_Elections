import os
import requests

from env_utils import load_dotenv

load_dotenv()

url = "https://resultadoelectoral.onpe.gob.pe/presentacion-backend/resumen-general/participantes?idEleccion=10&tipoFiltro=ubigeo_nivel_03&idAmbitoGeografico=1&idUbigeoDepartamento=020000&idUbigeoProvincia=021600&idUbigeoDistrito=021606"

headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://resultadoelectoral.onpe.gob.pe/",
}

cf = os.environ.get("ONPE_CF_CLEARANCE", "").strip()
if not cf:
    raise SystemExit('Missing ONPE_CF_CLEARANCE env var (cf_clearance cookie value).')

cookies = {"cf_clearance": cf}

r = requests.get(url, headers=headers, cookies=cookies, timeout=30)

print("status:", r.status_code)
print("content-type:", r.headers.get("content-type"))
print("first200:", r.text[:200])

# Try JSON parse
data = r.json()
print("json type:", type(data))
print(data[:1] if isinstance(data, list) else data)