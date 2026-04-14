import os
import time
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Tuple

import requests

from env_utils import load_dotenv

try:
    from tqdm import tqdm  # type: ignore
except Exception:  # pragma: no cover
    tqdm = None

BASE_URL = "https://resultadoelectoral.onpe.gob.pe/presentacion-backend"
ID_ELECCION = 10


@dataclass(frozen=True)
class Ubigeo:
    departamento: str  # e.g. "020000"
    provincia: str  # e.g. "021600"
    distrito: str  # e.g. "021602"


def _headers() -> Dict[str, str]:
    return {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/146.0.0.0 Safari/537.36"
        ),
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://resultadoelectoral.onpe.gob.pe/",
    }


def _session() -> requests.Session:
    cf = os.environ.get("ONPE_CF_CLEARANCE", "").strip()
    if not cf:
        raise SystemExit(
            "Missing ONPE_CF_CLEARANCE env var.\n"
            "Set it to your Chrome `cf_clearance` cookie value (ONLY the value, not the full Cookie header).\n"
            "Example:\n"
            '  export ONPE_CF_CLEARANCE="RQ.gmGoC..."\n'
        )

    s = requests.Session()
    s.headers.update(_headers())
    s.cookies.set("cf_clearance", cf)
    return s


def _get_json(s: requests.Session, url: str) -> dict:
    r = s.get(url, timeout=45)
    r.raise_for_status()
    return r.json()


def list_departamentos(s: requests.Session, ambito: int) -> List[str]:
    url = f"{BASE_URL}/ubigeos/departamentos?idEleccion={ID_ELECCION}&idAmbitoGeografico={ambito}"
    obj = _get_json(s, url)
    return [d["ubigeo"] for d in (obj.get("data") or [])]


def list_provincias(s: requests.Session, ambito: int, ubigeo_departamento: str) -> List[str]:
    url = (
        f"{BASE_URL}/ubigeos/provincias?idEleccion={ID_ELECCION}"
        f"&idAmbitoGeografico={ambito}&idUbigeoDepartamento={ubigeo_departamento}"
    )
    obj = _get_json(s, url)
    return [p["ubigeo"] for p in (obj.get("data") or [])]


def list_distritos(s: requests.Session, ambito: int, ubigeo_provincia: str) -> List[str]:
    url = (
        f"{BASE_URL}/ubigeos/distritos?idEleccion={ID_ELECCION}"
        f"&idAmbitoGeografico={ambito}&idUbigeoProvincia={ubigeo_provincia}"
    )
    obj = _get_json(s, url)
    return [d["ubigeo"] for d in (obj.get("data") or [])]


def fetch_totales_distrito(s: requests.Session, ambito: int, u: Ubigeo) -> dict:
    url = (
        f"{BASE_URL}/resumen-general/totales?idEleccion={ID_ELECCION}"
        f"&tipoFiltro=ubigeo_nivel_03&idAmbitoGeografico={ambito}"
        f"&idUbigeoDepartamento={u.departamento}&idUbigeoProvincia={u.provincia}&idUbigeoDistrito={u.distrito}"
    )
    obj = _get_json(s, url)
    return obj.get("data") or {}


def fetch_participantes_distrito(s: requests.Session, ambito: int, u: Ubigeo) -> List[dict]:
    url = (
        f"{BASE_URL}/resumen-general/participantes?idEleccion={ID_ELECCION}"
        f"&tipoFiltro=ubigeo_nivel_03&idAmbitoGeografico={ambito}"
        f"&idUbigeoDepartamento={u.departamento}&idUbigeoProvincia={u.provincia}&idUbigeoDistrito={u.distrito}"
    )
    obj = _get_json(s, url)
    return obj.get("data") or []


def _as_float(x, default: float = 0.0) -> float:
    try:
        return float(x)
    except Exception:
        return default


def _as_int(x, default: int = 0) -> int:
    try:
        return int(x)
    except Exception:
        return default


def iter_ubigeos_ambito_1(s: requests.Session) -> Iterable[Ubigeo]:
    ambito = 1
    for dep in list_departamentos(s, ambito):
        for prov in list_provincias(s, ambito, dep):
            for dist in list_distritos(s, ambito, prov):
                yield Ubigeo(departamento=dep, provincia=prov, distrito=dist)


def extrapolar_distrito(
    totales: dict, participantes: List[dict]
) -> Tuple[Dict[str, int], Dict[str, float], float, int]:
    """
    Returns:
      - current_votes_by_candidate
      - remaining_votes_by_candidate (float; will be rounded at the end)
      - ac (actasContabilizadas %)
      - cvv (totalVotosValidos current)
    """
    ac = _as_float(totales.get("actasContabilizadas"), 0.0)
    cvv = _as_int(totales.get("totalVotosValidos"), 0)

    current: Dict[str, int] = {}
    for row in participantes:
        name = (row.get("nombreCandidato") or "").strip()
        if not name:
            continue
        current[name] = current.get(name, 0) + _as_int(row.get("totalVotosValidos"), 0)

    # Defaults: if AC==0 or CVV==0, we skip extrapolation (remaining=0).
    if ac <= 0.0 or cvv <= 0:
        return current, {k: 0.0 for k in current.keys()}, ac, cvv

    # Model formulas (document):
    # CVVD = (CVV * 100) / AC
    # CVVR = CVVD - CVV
    cvvd = (cvv * 100.0) / ac
    cvvr = max(0.0, cvvd - cvv)

    remaining: Dict[str, float] = {}
    for cand, votes_cand in current.items():
        pvvc = votes_cand / cvv  # safer than trusting porcentaje field
        remaining[cand] = cvvr * pvvc

    return current, remaining, ac, cvv


def merge_sum_int(a: Dict[str, int], b: Dict[str, int]) -> Dict[str, int]:
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, 0) + int(v)
    return out


def merge_sum_float(a: Dict[str, float], b: Dict[str, float]) -> Dict[str, float]:
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, 0.0) + float(v)
    return out


def compute_national_projection(
    s: requests.Session,
    ambito: int = 1,
    limit_distritos: Optional[int] = None,
    sleep_s: float = 0.0,
) -> Dict[str, dict]:
    current_total: Dict[str, int] = {}
    remaining_total: Dict[str, float] = {}

    processed = 0
    skipped_ac0 = 0
    skipped_cvv0 = 0

    it = iter_ubigeos_ambito_1(s)
    if tqdm is not None:
        it = tqdm(it, total=limit_distritos, desc="Distritos", unit="dist")

    for u in it:
        if limit_distritos is not None and processed >= limit_distritos:
            break

        tot = fetch_totales_distrito(s, ambito, u)
        parts = fetch_participantes_distrito(s, ambito, u)
        cur, rem, ac, cvv = extrapolar_distrito(tot, parts)

        if ac <= 0.0:
            skipped_ac0 += 1
        if cvv <= 0:
            skipped_cvv0 += 1

        current_total = merge_sum_int(current_total, cur)
        remaining_total = merge_sum_float(remaining_total, rem)

        processed += 1
        if sleep_s > 0:
            time.sleep(sleep_s)

    projected_total = {
        cand: current_total.get(cand, 0) + remaining_total.get(cand, 0.0)
        for cand in set(current_total) | set(remaining_total)
    }
    grand_total = sum(projected_total.values()) or 1.0

    out: Dict[str, dict] = {}
    for cand in sorted(projected_total.keys()):
        cur = current_total.get(cand, 0)
        rem = remaining_total.get(cand, 0.0)
        proj = cur + rem
        out[cand] = {
            "current_votes": cur,
            "pred_remaining_votes": rem,
            "projected_votes": proj,
            "projected_pct": (proj / grand_total) * 100.0,
        }

    out["_meta"] = {
        "ambito": ambito,
        "districts_processed": processed,
        "districts_skipped_ac0": skipped_ac0,
        "districts_skipped_cvv0": skipped_cvv0,
    }
    return out


def print_top4_plus_others(proj: Dict[str, dict]) -> None:
    rows = [(k, v) for k, v in proj.items() if k != "_meta"]
    rows.sort(key=lambda kv: kv[1]["projected_votes"], reverse=True)
    top = rows[:4]
    rest = rows[4:]

    def fmt_int(x) -> str:
        return f"{int(round(x)):,}"

    def fmt_pct(x) -> str:
        return f"{x:.3f}%"

    others_cur = sum(v["current_votes"] for _, v in rest)
    others_rem = sum(v["pred_remaining_votes"] for _, v in rest)
    others_proj = sum(v["projected_votes"] for _, v in rest)
    grand_proj = sum(v["projected_votes"] for _, v in rows) or 1.0

    table = []
    for cand, v in top:
        table.append(
            {
                "Candidate": cand,
                "Current": fmt_int(v["current_votes"]),
                "Pred remaining": fmt_int(v["pred_remaining_votes"]),
                "Projected": fmt_int(v["projected_votes"]),
                "% final": fmt_pct((v["projected_votes"] / grand_proj) * 100.0),
            }
        )

    table.append(
        {
            "Candidate": "OTHERS",
            "Current": fmt_int(others_cur),
            "Pred remaining": fmt_int(others_rem),
            "Projected": fmt_int(others_proj),
            "% final": fmt_pct((others_proj / grand_proj) * 100.0),
        }
    )

    cols = ["Candidate", "Current", "Pred remaining", "Projected", "% final"]
    widths = {c: max(len(c), max(len(r[c]) for r in table)) for c in cols}

    def line(ch: str) -> str:
        return "+".join(ch * (widths[c] + 2) for c in cols)

    def fmt(r: dict) -> str:
        parts = []
        for c in cols:
            v = r[c]
            align_right = c != "Candidate"
            parts.append(f" {v:>{widths[c]}}" if align_right else f" {v:<{widths[c]}}")
        return "|".join(parts)

    print()
    print(line("-"))
    print(fmt({c: c for c in cols}))
    print(line("="))
    for r in table:
        print(fmt(r))
    print(line("-"))


def main() -> None:
    load_dotenv()
    # Simple flags via env vars (keep it dependency-free).
    ambito = int(os.environ.get("ONPE_AMBITO", "1"))
    limit = os.environ.get("ONPE_LIMIT_DISTRICTS")
    limit_districts = int(limit) if limit else None
    sleep_s = float(os.environ.get("ONPE_SLEEP_S", "0"))

    s = _session()
    proj = compute_national_projection(
        s, ambito=ambito, limit_distritos=limit_districts, sleep_s=sleep_s
    )
    meta = proj.get("_meta", {})
    print(
        f"Processed districts: {meta.get('districts_processed')} | "
        f"Skipped AC==0: {meta.get('districts_skipped_ac0')} | "
        f"Skipped CVV==0: {meta.get('districts_skipped_cvv0')}"
    )
    print_top4_plus_others(proj)


if __name__ == "__main__":
    main()

