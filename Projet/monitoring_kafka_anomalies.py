from airflow import DAG
from airflow.providers.apache.kafka.operators.consume import KafkaConsumerOperator
from airflow.providers.elasticsearch.operators.elasticsearch import ElasticsearchOperator
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import json
import time

# Fonction pour analyser les prix des cryptos et détecter les anomalies
def analyze_prices(**kwargs):
    # Consulter les données passées dans XCom (les données de Kafka)
    ti = kwargs['ti']
    messages = ti.xcom_pull(task_ids='consume_kafka_messages')
    
    anomalies = []
    for message in messages:
        symbol = message['symbol']
        price = message['price']
        timestamp = message['timestamp']

        # Exemple de logique pour détecter une chute de prix de 10% en 1 minute
        # (à adapter selon la logique spécifique de votre projet)
        if price < 0.9 * message['previous_price']:  # Hypothèse d'une chute de 10%
            anomaly = {
                "symbol": symbol,
                "timestamp": timestamp,
                "price": price,
                "previous_price": message['previous_price'],
                "anomaly_type": "Price drop > 10%"
            }
            anomalies.append(anomaly)

    if anomalies:
        ti.xcom_push(key='anomalies', value=anomalies)

# Fonction pour stocker les alertes dans Elasticsearch
def store_alerts_in_es(**kwargs):
    ti = kwargs['ti']
    anomalies = ti.xcom_pull(task_ids='analyze_prices', key='anomalies')

    if anomalies:
        # Connexion à Elasticsearch
        from elasticsearch7 import Elasticsearch
        es = Elasticsearch("http://localhost:9200")
        
        for anomaly in anomalies:
            try:
                # Insérer l'anomalie dans Elasticsearch
                es.index(index="alerts", document=anomaly)
                print(f"Alert stored in Elasticsearch: {anomaly}")
            except Exception as e:
                print(f"Error storing anomaly in Elasticsearch: {e}")

# Définition du DAG
dag = DAG(
    'monitoring_kafka_anomalies',
    default_args={
        'owner': 'airflow',
        'retries': 1,
        'retry_delay': timedelta(minutes=5),
    },
    description='Surveillance des flux de données financières et détection d\'anomalies',
    schedule_interval=timedelta(minutes=1),  # Exécuter toutes les minutes
    start_date=datetime(2025, 5, 12),
    catchup=False,  # Ne pas exécuter les tâches manquées
)

# Tâche 1: Consommer les messages Kafka
consume_kafka = KafkaConsumerOperator(
    task_id='consume_kafka_messages',
    topic='prices',
    kafka_conn_id='kafka_default',  # Assurez-vous que la connexion Kafka est correctement configurée
    group_id='monitoring_group',
    dag=dag
)

# Tâche 2: Analyser les prix pour détecter les anomalies
analyze_prices_task = PythonOperator(
    task_id='analyze_prices',
    python_callable=analyze_prices,
    provide_context=True,
    dag=dag
)

# Tâche 3: Stocker les alertes dans Elasticsearch
store_alerts = PythonOperator(
    task_id='store_alerts_in_es',
    python_callable=store_alerts_in_es,
    provide_context=True,
    dag=dag
)

# Définir l'ordre d'exécution des tâches
consume_kafka >> analyze_prices_task >> store_alerts
