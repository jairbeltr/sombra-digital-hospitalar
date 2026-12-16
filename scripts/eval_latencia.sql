-- Extração das métricas de latência de sincronização (Tabela tab:resultados)
-- Tabela persistida pelo Cygnus no TimescaleDB
-- Requisito: payload NGSI-v2 enviado com atributo TimeInstant (DateTime, ISO-8601 UTC)

WITH eventos AS (
    SELECT
        recvtime,
        COALESCE(
            NULLIF(TRIM(timeinstant), '')::timestamptz,
            recvtime
        ) AS timeinstant,
        (EXTRACT(EPOCH FROM (
            recvtime - COALESCE(NULLIF(TRIM(timeinstant), '')::timestamptz, recvtime)
        )) * 1000.0) AS latencia_ms
    FROM hospital.urgencias_paciente001_paciente
    WHERE recvtime IS NOT NULL
)
SELECT
    'Série completa' AS regime,
    COUNT(*) AS n,
    ROUND(PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY latencia_ms)::numeric, 1) AS mediana_ms,
    ROUND(PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY latencia_ms)::numeric, 1) AS p95_ms
FROM eventos
UNION ALL
SELECT
    'Regime estacionário (< 2000 ms)' AS regime,
    COUNT(*) AS n,
    ROUND(PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY latencia_ms)::numeric, 1) AS mediana_ms,
    ROUND(PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY latencia_ms)::numeric, 1) AS p95_ms
FROM eventos
WHERE latencia_ms < 2000.0;
