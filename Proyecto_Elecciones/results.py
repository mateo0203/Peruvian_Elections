import requests

url = "https://resultadoelectoral.onpe.gob.pe/presentacion-backend/resumen-general/participantes?idEleccion=10&tipoFiltro=eleccion"

headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://resultadoelectoral.onpe.gob.pe/",
}

cookies = {
    # Temporary: this value expires; refresh from Chrome when needed.
    "cf_clearance": "RQ.gmGoCqqkS5PpOWZbB.mVe9eC2Pb49RgOgQTXeJzM-1776180382-1.2.1.1-AVdSfwfSuFlPF.U7Am9bRLaZbPGEr6kLPH.Q0.5oF6EkHfUQAPJNAvyMlTv_QGxdOEoNnjnofeZd47j.Ptfp2BybKVHNTnsGfMaLUk9iHt5mvthWbjk9Qx2GWG2SFcAJusjm9EG4OVQtk7qeAwJAj.SzULBVkGi_3.BlHQjyCApNXbET3MEJKXeTd2_BIpck7TfFbYE3V95zwe8doOqpIy3QNm.5p3mMtDcXMKDEGZDef_CbvuAQzCZlDuMhbzDokvAJJcV6.tbRKwChwBe39Zg0GqVCyTmXMwyig.U0H3VWMGCptLrHjIhARMhyxO57iCFGfrccyYLzKta0vrnElw"
}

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
