import os
import requests

from env_utils import load_dotenv

load_dotenv()

url = "https://resultadoelectoral.onpe.gob.pe/presentacion-backend/resumen-general/participantes?idEleccion=10&tipoFiltro=eleccion"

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
r.raise_for_status()

payload = r.json()
rows = payload.get("data", [])
if not isinstance(rows, list) or not rows:
    raise SystemExit("No data returned in payload['data'].")

def as_int(x, default=0) -> int:
    try:
        return int(x)
    except Exception:
        return default

sorted_rows = sorted(rows, key=lambda r: as_int(r.get("totalVotosValidos")), reverse=True)
total_votes = sum(as_int(r.get("totalVotosValidos")) for r in sorted_rows)
if total_votes <= 0:
    raise SystemExit("Total votes was 0; cannot compute percentages.")

top_n = 4
top = sorted_rows[:top_n]
rest = sorted_rows[top_n:]

def norm_row(r):
    votes = as_int(r.get("totalVotosValidos"))
    return {
        "Candidate": (r.get("nombreCandidato") or "").strip(),
        "Party": (r.get("nombreAgrupacionPolitica") or "").strip(),
        "Valid votes": f"{votes:,}",
        "% valid": f"{(votes / total_votes * 100):.3f}%",
    }

table_rows = [norm_row(r) for r in top]
others_votes = sum(as_int(r.get("totalVotosValidos")) for r in rest)
table_rows.append(
    {
        "Candidate": "OTHERS",
        "Party": f"{len(rest)} candidates",
        "Valid votes": f"{others_votes:,}",
        "% valid": f"{(others_votes / total_votes * 100):.3f}%",
    }
)

cols = ["Candidate", "Party", "Valid votes", "% valid"]
widths = {c: max(len(c), max(len(str(r.get(c, ""))) for r in table_rows)) for c in cols}

def line(sep="-"):
    return "+".join(sep * (widths[c] + 2) for c in cols)

def fmt_row(r):
    parts = []
    for c in cols:
        v = str(r.get(c, ""))
        align_right = c in ("Valid votes", "% valid")
        parts.append(f" {v:>{widths[c]}}" if align_right else f" {v:<{widths[c]}}")
    return "|".join(parts)

print()
print(line("-"))
print(fmt_row({c: c for c in cols}))
print(line("="))
for r in table_rows:
    print(fmt_row(r))
print(line("-"))
print(f"Total valid votes: {total_votes:,}")
