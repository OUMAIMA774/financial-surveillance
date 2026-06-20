from kafka import KafkaConsumer
from elasticsearch7 import Elasticsearch
import json
import time
from datetime import datetime, timezone
from collections import defaultdict, deque
from tasks import envoyer_alerte  # Pas d'envoi email immédiat ici

# Connexion à Elasticsearch
es = Elasticsearch("http://localhost:9200")

# Connexion à Kafka
consumer = KafkaConsumer(
    'prices',
    bootstrap_servers='localhost:9092',
    auto_offset_reset='latest',
    value_deserializer=lambda m: json.loads(m.decode('utf-8')),
    enable_auto_commit=True
)

historiques = defaultdict(lambda: deque(maxlen=60))

print("📥 Consommateur multi-monnaies démarré...\n")

for message in consumer:
    data = message.value
    symbol = data['symbol']
    prix_actuel = data['price']
    timestamp = data['timestamp']

    historiques[symbol].append((time.time(), prix_actuel))
    histo = historiques[symbol]

    print(f"[{timestamp}] 🔎 {symbol} : {prix_actuel} USD")

    if len(histo) >= 2:
        prix_initial = histo[0][1]
        chute = ((prix_initial - prix_actuel) / prix_initial) * 100

        if chute >= 10:
            alerte = {
                "symbol": symbol,
                "timestamp": timestamp,
                "@timestamp": datetime.now(timezone.utc).isoformat(),
                "prix_actuel": prix_actuel,
                "prix_initial": prix_initial,
                "chute_pct": round(chute, 2)
            }

            try:
                es.index(index="anomalies", document=alerte)
                print(f"⚠️ {symbol} : ALERTE enregistrée dans 'anomalies' : {alerte}")

                # Juste appeler la tâche d'alerte console ou autre traitement sans email immédiat
                envoyer_alerte.delay(symbol, chute)

                # **Ne plus appeler envoyer_alerte_email.delay() ici !**

            except Exception as e:
                print(f"❌ Erreur lors de l'enregistrement Elasticsearch : {e}")
        else:
            print(f"ℹ️ {symbol} : Aucune anomalie détectée (chute : {round(chute, 2)}%)")
