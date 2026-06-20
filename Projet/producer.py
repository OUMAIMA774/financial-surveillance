from kafka import KafkaProducer
import json
import time
import random

# Connexion à Kafka
producer = KafkaProducer(
    bootstrap_servers='localhost:9092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)


# Liste des cryptos à simuler
cryptos = {
    "BTC": (20000, 30000),
    "ETH": (1000, 2000),
    "DOGE": (0.05, 0.15)
}

print("🚀 Simulation multi-monnaies en cours...")

while True:
    for symbol, (min_price, max_price) in cryptos.items():
        prix = round(random.uniform(min_price, max_price), 4)

        # Simuler une chute toutes les 30 secondes
        if int(time.time()) % 30 == 0:
            prix = round(prix * 0.85, 4)

        message = {
            "timestamp": time.strftime('%Y-%m-%d %H:%M:%S'),
            "symbol": symbol,
            "price": prix
        }

        print(f"📤 Envoi à Kafka : {message}")
        producer.send("prices", message)

    time.sleep(1)
