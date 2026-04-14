import requests

url = "https://resultadoelectoral.onpe.gob.pe/presentacion-backend/resumen-general/participantes?idEleccion=10&tipoFiltro=ubigeo_nivel_03&idAmbitoGeografico=1&idUbigeoDepartamento=020000&idUbigeoProvincia=021600&idUbigeoDistrito=021606"

headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://resultadoelectoral.onpe.gob.pe/",
}

cookies = {
    "cf_clearance": "RQ.gmGoCqqkS5PpOWZbB.mVe9eC2Pb49RgOgQTXeJzM-1776180382-1.2.1.1-AVdSfwfSuFlPF.U7Am9bRLaZbPGEr6kLPH.Q0.5oF6EkHfUQAPJNAvyMlTv_QGxdOEoNnjnofeZd47j.Ptfp2BybKVHNTnsGfMaLUk9iHt5mvthWbjk9Qx2GWG2SFcAJusjm9EG4OVQtk7qeAwJAj.SzULBVkGi_3.BlHQjyCApNXbET3MEJKXeTd2_BIpck7TfFbYE3V95zwe8doOqpIy3QNm.5p3mMtDcXMKDEGZDef_CbvuAQzCZlDuMhbzDokvAJJcV6.tbRKwChwBe39Zg0GqVCyTmXMwyig.U0H3VWMGCptLrHjIhARMhyxO57iCFGfrccyYLzKta0vrnElw; _gid=GA1.3.486343717.1776180383; _clck=ehvlg4%5E2%5Eg57%5E0%5E2295; _gcl_au=1.1.756389465.1776180394; _ga=GA1.1.1664219600.1776112738; _clsk=mcpkwg%5E1776180396866%5E3%5E1%5Ey.clarity.ms%2Fcollect; _ga_7GJZHZKMC1=GS2.1.s1776180382$o1$g1$t1776180404$j38$l0$h0; _ga_L4PTJGHR0P=GS2.1.s1776180398$o1$g0$t1776180405$j53$l0$h0; _ga_7X9XC2V582=GS2.1.s1776179798$o5$g1$t1776182660$j60$l0$h548839482"
}

r = requests.get(url, headers=headers, cookies=cookies, timeout=30)

print("status:", r.status_code)
print("content-type:", r.headers.get("content-type"))
print("first200:", r.text[:200])

# Try JSON parse
data = r.json()
print("json type:", type(data))
print(data[:1] if isinstance(data, list) else data)



# Solo hay dos ambitos geograficos
# Hay url de regiones (departamentos) : https://resultadoelectoral.onpe.gob.pe/presentacion-backend/ubigeos/departamentos?idEleccion=10&idAmbitoGeografico=1
# Hay url de provincias : https://resultadoelectoral.onpe.gob.pe/presentacion-backend/ubigeos/provincias?idEleccion=10&idAmbitoGeografico=1&idUbigeoDepartamento=020000
# Hay url de regiones (departamentos) : https://resultadoelectoral.onpe.gob.pe/presentacion-backend/ubigeos/departamentos?idEleccion=10&idAmbitoGeografico=1
# Hay url de distritos : https://resultadoelectoral.onpe.gob.pe/presentacion-backend/ubigeos/distritos?idEleccion=10&idAmbitoGeografico=1&idUbigeoProvincia=020200
#
# Hay url de votos
#
