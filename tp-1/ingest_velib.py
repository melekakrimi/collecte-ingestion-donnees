import requests
import oracledb
import os
import json
import hashlib
import uuid
from dotenv import load_dotenv

# Charger les variables du fichier .env
load_dotenv()

# Récupérer les paramètres de connexion
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_DSN = os.getenv("DB_DSN")

URL = "https://velib-metropole-opendata.smovengo.cloud/opendata/Velib_Metropole/station_status.json"

def fetch():
    response = requests.get(URL, timeout=10)
    response.raise_for_status()

    data = response.json()
    stations = data["data"]["stations"]

    return stations


def store(items: list[dict], run_id: str) -> tuple[int, int]:

    conn = oracledb.connect(
        user=DB_USER,
        password=DB_PASSWORD,
        dsn=DB_DSN
    )
    cursor = conn.cursor()
    cursor.setinputsizes(payload=oracledb.DB_TYPE_JSON)

    inserted = 0
    duplicates = 0

    sql = """
        INSERT INTO velib_raw (
            source,
            endpoint,
            external_id,
            run_id,
            payload,
            payload_hash
        )
        VALUES (
            :source,
            :endpoint,
            :external_id,
            :run_id,
            :payload,
            :payload_hash
        )
    """
    for item in items:

        external_id = str(item["station_id"])
        payload = json.dumps(item, sort_keys=True, ensure_ascii=False)
        payload_hash = hashlib.sha256(
            payload.encode("utf-8")
        ).hexdigest()
        try:
            cursor.execute(sql, {
                "source": "velib",
                "endpoint": URL,
                "external_id": external_id,
                "run_id": run_id,
                "payload": item,
                "payload_hash": payload_hash
            })

            inserted += 1

        except oracledb.IntegrityError as e:
            if e.args[0].code == 1:
                duplicates += 1
            else:
                raise

    conn.commit()
    cursor.close()
    conn.close()

    return inserted, duplicates


def main():

    run_id = str(uuid.uuid4())
    stations = fetch()
    inserted, duplicates = store(stations, run_id)

    print(
        f"run {run_id} : "
        f"{inserted} insérées, {duplicates} doublons"
    )


if __name__ == "__main__":
    main()

