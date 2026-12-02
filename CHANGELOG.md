# Cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/); versiones según
[SemVer](https://semver.org/lang/es/).

## Sin publicar

## [0.1.0] — 2026-12-01

Primera versión.

- Factor de actualización del artículo 17-A del CFF: INPC del mes anterior al más reciente entre el del mes anterior al más antiguo, a diezmilésimos, nunca menor a 1, con el último INPC publicado cuando falta el del mes.
- Recargos del artículo 21: un mes por cada mes o fracción desde el día del vencimiento, tasa de mora igual a la de prórroga de la Ley de Ingresos más 50 % redondeada a centésimos, tope de cinco años.
- INPC mensual de julio de 2018 a octubre de 2026 (INEGI, publicado en el DOF, con la nota de cada mes) y tasas de recargos de 2021 a 2027 (Ley de Ingresos de cada año).
- Avisos cuando falta un INPC o una tasa; nunca se inventan.
- Importe a pagar ajustado a pesos conforme al artículo 20 del CFF.
- Paquete de JavaScript (ESM con tipos) y de Python (biblioteca estándar) con la misma batería `casos.json`, línea de comandos y página de demostración en `docs/`.
