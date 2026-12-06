# TP1 – Collecte et ingestion des données Vélib’

## 1. Présentation du TP

Dans ce TP, l'objectif est de récupérer des données à partir d'une API publique et de les enregistrer dans une base de données Oracle, plus précisément dans le schéma STAGING.

Pour réaliser ce travail, j'ai choisi l'API Open Data de Vélib’ Métropole. Elle permet de récupérer des informations sur les stations, notamment le nombre de vélos disponibles et le nombre de places libres.

## 2. Source des données

J'ai utilisé l'API suivante :

- **Nom :** Vélib’ Métropole Open Data
- **URL :** https://velib-metropole-opendata.smovengo.cloud/opendata/Velib_Metropole/station_status.json
- **Chemin des données :** `data.stations`
- **Identifiant d'une station :** `station_id`

Les informations récupérées sont au format JSON.

## 3. Organisation du projet

Le projet est organisé de la manière suivante :

Collecte & ingestion de données/
│
├── sql/
│   ├── 000_create_schemas.sql
│   └── 001_init_staging.sql
│
├── tp-1/
│   ├── sql/
│   │   ├── 001_init_staging.sql
│   │   └── 002_init_velib.sql
│   ├── .env
│   └── ingest_velib.py
│
├── .gitignore
├── ingest_meteo.py
└── README.md


Le dossier tp-1 contient les fichiers utilisés pour réaliser l'ingestion des données Vélib’. Le fichier `ingest_meteo.py` correspond au précédent travail sur les données météo.

## 4. Outils et technologies utilisés

Pour réaliser ce TP, j'ai utilisé :

- Python pour développer le programme d'ingestion.
- Oracle Database Free pour stocker les données.
- Docker Desktop pour exécuter Oracle.
- SQL Developer pour créer la table et vérifier les résultats.
- VS Code pour écrire et exécuter le code.
- Git et GitHub pour gérer le projet.

J'ai également utilisé les bibliothèques Python `requests`, `oracledb` et `python-dotenv`.

## 5. Configuration de la connexion

Les informations nécessaires à la connexion avec Oracle sont enregistrées dans un fichier `.env`.

```env
DB_USER=staging
DB_PASSWORD=********
DB_DSN=localhost:1521/FREEPDB1
```

Ce fichier permet de séparer les informations de connexion du code Python. Il est exclu du dépôt GitHub pour protéger les informations confidentielles.

## 6. Création de la table STAGING

J'ai créé une table appelée `VELIB_RAW` dans le schéma STAGING pour conserver les données récupérées depuis l'API.

Elle contient les informations suivantes :

- `id` : identifiant de chaque ligne.
- `source` : nom de la source des données.
- `endpoint` : adresse de l'API utilisée.
- `external_id` : identifiant de la station Vélib’.
- `ingested_at` : date et heure de l'enregistrement.
- `run_id` : identifiant de chaque exécution du programme.
- `payload` : données complètes de la station au format JSON.
- `payload_hash` : empreinte permettant de reconnaître les contenus identiques.

J'ai aussi ajouté une contrainte UNIQUE sur les colonnes `source`, `external_id` et `payload_hash` pour éviter d'enregistrer plusieurs fois le même contenu.

## 7. Fonctionnement du programme Python

Le programme est organisé autour de deux fonctions principales :

**La fonction `fetch()`**

Elle permet de contacter l'API, de récupérer les données JSON et d'extraire la liste des stations.

**La fonction `store()`**

Elle prend les stations récupérées et les enregistre dans la table `VELIB_RAW`.

Pour chaque station, le programme récupère son identifiant et calcule une empreinte SHA-256 de son contenu. Si une version identique existe déjà, elle est considérée comme un doublon. Sinon, une nouvelle ligne est insérée.

Un `run_id` est également généré à chaque exécution pour pouvoir retrouver les données collectées pendant chaque lancement.

## 8. Exécution du programme

Pour lancer le programme, j'utilise la commande suivante depuis le dossier principal du projet :

```bash
python tp-1/ingest_velib.py
```

## 9. Vérification des résultats

Après l'exécution, j'ai utilisé SQL Developer pour vérifier que les données ont bien été enregistrées.

Pour connaître le nombre total de lignes :

```sql
SELECT COUNT(*)
FROM velib_raw;
```

Pour consulter les données de chaque exécution :

```sql
SELECT run_id,
       COUNT(*) AS lignes,
       MIN(ingested_at) AS debut
FROM velib_raw
GROUP BY run_id
ORDER BY debut;
```

J'ai également vérifié le contenu JSON avec `JSON_VALUE()` pour extraire le nombre de vélos disponibles d'une station.

## 10. Résultats des tests

J'ai exécuté le programme quatre fois afin de vérifier son fonctionnement et la détection des doublons.

| Exécution | Lignes insérées | Doublons |
|---|---:|---:|
| 1ère exécution | 1525 | 0 |
| 2ème exécution | 130 | 1395 |
| 3ème exécution | 150 | 1375 |
| 4ème exécution | 297 | 1228 |
| **Total** | **2102** | **3998** |

Les résultats changent d'une exécution à l'autre parce que certaines informations des stations peuvent évoluer entre deux collectes.

Le programme conserve les nouvelles versions des données et ignore les contenus déjà enregistrés.

## 11. Test de gestion des erreurs

J'ai également testé le comportement du programme lorsque l'API n'est pas accessible.

Pour cela, j'ai remplacé temporairement l'adresse de l'API par une URL incorrecte.

Le programme a affiché une erreur HTTP 403 (Forbidden). Grâce à `response.raise_for_status()`, l'erreur a été détectée et le programme s'est arrêté avant l'enregistrement des données.

J'ai ensuite remis l'adresse correcte et relancé le programme. L'ingestion a fonctionné normalement.

## 12. Conclusion

Ce TP m'a permis de mettre en pratique les différentes étapes d'une ingestion de données depuis une API vers une base de données Oracle.

J'ai appris à récupérer des données JSON avec Python, à les enregistrer dans une table STAGING, à détecter les doublons et à conserver les différentes versions des données.

J'ai aussi pu vérifier le fonctionnement du programme avec SQL Developer et tester sa réaction lorsqu'une erreur se produit pendant la récupération des données.