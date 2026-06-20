# dag_monitoring.py
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import subprocess
import os

# Définir les arguments par défaut du DAG
default_args = {
    'owner': 'airflow',
    'start_date': datetime(2023, 5, 12),
}

# Définir le DAG
dag = DAG('monitoring_kafka_elasticsearch', default_args=default_args, schedule=None)


# Définir le chemin du répertoire actuel où se trouvent les fichiers
project_dir = os.path.dirname(os.path.abspath(__file__))

# Tâche pour exécuter le producteur Kafka
def run_producer():
    subprocess.run(["python", os.path.join(project_dir, "producer.py")], check=True)

# Tâche pour exécuter le consommateur Kafka
def run_consumer():
    subprocess.run(["python", os.path.join(project_dir, "consumer.py")], check=True)

# Définir les tâches dans le DAG
task_producer = PythonOperator(
    task_id='run_producer',
    python_callable=run_producer,
    dag=dag,
)

task_consumer = PythonOperator(
    task_id='run_consumer',
    python_callable=run_consumer,
    dag=dag,
)

# Définir les dépendances entre les tâches
task_producer >> task_consumer  # Exécuter le producteur avant le consommateur
