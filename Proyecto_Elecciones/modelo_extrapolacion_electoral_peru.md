# Modelo de Extrapolación de Resultados Electorales (Perú)

## Contexto del Proyecto
Este documento define la lógica para un modelo de extrapolación de las elecciones peruanas. El objetivo es proyectar el resultado final (100%) partiendo de los datos actuales que están al 76% de actas contabilizadas.

## Supuestos del Modelo
- Los votos restantes van a tener la misma cantidad de votos validos que los que ya se procesaron
- El comportamiento de los votos restantes será proporcional a la tendencia actual a nivel de Distrito.

## Variables y Siglas
- **AC**: Actas contabilizadas en porcentaje.
- **CVV**: Cantidad de votos válidos actuales.
- **PVVC**: Porcentaje de votos por candidato actual.
- **CVVC**: Cantidad de votos por candidato actual.

## Fórmulas de Cálculo

### 1. Votos Válidos Disponibles (Totales estimados)
$$
CVVD = \frac{CVV \cdot 100}{AC}
$$

### 2. Votos Válidos Restantes (Lo que falta contar)
$$
CVVR = CVVD - CVV
$$

### 3. Votos Restantes por Candidato
$$
CVVRC = CVVR \cdot PVVC
$$

## Estrategia de Agregación (Bottom-Up)

1. Calcular **CVVRC** por cada Distrito individual (**CVVRCD**).
2. Sumar resultados de distritos para obtener el total de la Provincia (**CVVRCP**).
3. Sumar resultados de provincias para obtener el total de la Región (**CVVRCR**).
4. Sumar resultados de regiones para obtener el total por Ámbito (**CVVRCA**).
5. Sumar todos los ámbitos para obtener el Total Nacional (**CVVRCT**).

## Salida Esperada

Generar una tabla de predicciones finales con los siguientes campos por candidato:

- Nombre del Candidato
- Votos Actuales (Raw)
- Predicción de Votos Restantes (**CVVRC**)
- Total de Votos Proyectados (Votos Actuales + Proyectados)
- Porcentaje Final Estimado

## Urls de Data de la onpe

- Solo hay dos ambitos geograficos (1: Peru, 2: Extranjero)
- Hay url de regiones (departamentos) : https://resultadoelectoral.onpe.gob.pe/presentacion-backend/ubigeos/departamentos?idEleccion=10&idAmbitoGeografico=1
--Ejemplo de data: 
{
  "success": true,
  "message": "",
  "data": [
    {
      "ubigeo": "010000",
      "nombre": "AMAZONAS"
    },
    {
      "ubigeo": "020000",
      "nombre": "ÁNCASH"
    },
  ]
}

- Hay url de provincias : https://resultadoelectoral.onpe.gob.pe/presentacion-backend/ubigeos/provincias?idEleccion=10&idAmbitoGeografico=1&idUbigeoDepartamento=020000

--Ejemplo de data: 
{
  "success": true,
  "message": "",
  "data": [
    {
      "ubigeo": "020200",
      "nombre": "AIJA"
    },
    {
      "ubigeo": "021600",
      "nombre": "ANTONIO RAIMONDI"
    },
  ]
}


- Hay url de distritos : https://resultadoelectoral.onpe.gob.pe/presentacion-backend/ubigeos/distritos?idEleccion=10&idAmbitoGeografico=1&idUbigeoProvincia=020200

--Ejemplo de data: 
{
  "success": true,
  "message": "",
  "data": [
    {
      "ubigeo": "020201",
      "nombre": "AIJA"
    },
    {
      "ubigeo": "020203",
      "nombre": "CORIS"
    },
    {
      "ubigeo": "020205",
      "nombre": "HUACLLAN"
    },
  ]
}

- Hay url de votos: https://resultadoelectoral.onpe.gob.pe/presentacion-backend/resumen-general/participantes?idEleccion=10&tipoFiltro=ubigeo_nivel_03&idAmbitoGeografico=1&idUbigeoDepartamento=020000&idUbigeoProvincia=021600&idUbigeoDistrito=021602
--Ejemplo de data: 
{
  "success": true,
  "message": "",
  "data": [
    {
      "nombreAgrupacionPolitica": "PARTIDO POLÍTICO PRIN",
      "codigoAgrupacionPolitica": 30,
      "nombreCandidato": "WALTER GILMER CHIRINOS PURIZAGA",
      "dniCandidato": "18870364",
      "totalVotosValidos": 0,
      "porcentajeVotosValidos": 0,
      "porcentajeVotosEmitidos": 0
    },
  ]
}

- Hay url de resultados totales: https://resultadoelectoral.onpe.gob.pe/presentacion-backend/resumen-general/totales?idEleccion=10&tipoFiltro=ubigeo_nivel_03&idAmbitoGeografico=1&idUbigeoDepartamento=010000&idUbigeoProvincia=010200&idUbigeoDistrito=010202

--Ejemplo de data: 
{
  "success": true,
  "message": "",
  "data": {
    "actasContabilizadas": 82.353,
    "contabilizadas": 28,
    "totalActas": 34,
    "participacionCiudadana": 50.304,
    "actasEnviadasJee": 2.941,
    "enviadasJee": 1,
    "actasPendientesJee": 14.706,
    "pendientesJee": 5,
    "fechaActualizacion": 1776187946367,
    "idUbigeoDepartamento": 140000,
    "idUbigeoProvincia": 140100,
    "idUbigeoDistrito": 140101,
    "idUbigeoDistritoElectoral": 15,
    "totalVotosEmitidos": 4720,
    "totalVotosValidos": 3446,
    "porcentajeVotosEmitidos": 100,
    "porcentajeVotosValidos": 100
  }
}

Los URLS se alimentan entre si: 
- El de regiones necesita el ambito geografico 
- El de provincias necesita el idUbigeoDepartamento
- El de distritos necesita el idUbigeoProvincia
- EL de participantes necesita ambito geografico, idUbigeoDepartamento, idUbigeoProvincia, idUbigeoDistrito
- El de votos totales necesita ambito geografico, idUbigeoDepartamento, idUbigeoProvincia, idUbigeoDistrito

### Aclaraciones
- El ambito geografico 1 y 2 siguen el mismo formato para las regiones, provincias y distritos. En el ambito 2 regiones=continentes, provincias=paises, distritos=ciudades. No cambiaron el formato para no complicar la data




