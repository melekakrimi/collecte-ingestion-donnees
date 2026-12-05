-- Table brute des données Vélib'

CREATE TABLE velib_raw (
    -- Identifiant technique
    id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    -- Nom de la source
    source VARCHAR2(100) NOT NULL,

    -- URL de l'API appelée
    endpoint VARCHAR2(500) NOT NULL,

    -- Identifiant unique de la station dans l'API
    external_id VARCHAR2(200) NOT NULL,

    -- Date d'ingestion
    ingested_at TIMESTAMP WITH TIME ZONE DEFAULT SYSTIMESTAMP NOT NULL,

    -- Identifiant de l'exécution du script
    run_id VARCHAR2(100) NOT NULL,

    -- Réponse brute de l'API
    payload JSON NOT NULL,

    -- Empreinte SHA-256 du contenu
    payload_hash VARCHAR2(64) NOT NULL,

    -- Empêche les doublons
    CONSTRAINT uq_velib_raw
    UNIQUE (source, external_id, payload_hash)
);