# Modelo de Extrapolación de Resultados Electorales (Perú)

## Contexto del Proyecto
Este documento define la lógica para un modelo de extrapolación de las elecciones peruanas. El objetivo es proyectar el resultado final (100%) partiendo de los datos actuales que están al 76% de actas contabilizadas.

## Supuestos del Modelo
- Los votos restantes van a tener la misma cantidad de votos validos que los que ya se procesaron
- El comportamiento de los votos restantes (24%) será proporcional a la tendencia actual a nivel de Distrito.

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
